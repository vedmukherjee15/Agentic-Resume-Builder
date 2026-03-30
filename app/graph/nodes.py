from copy import deepcopy

from app.graph.state import ResumeAgentState
from app.retrieval.retriever import retrieve_evidence
from app.schemas.rewrite import BulletDiff, RewriteAction, RewritePlan, ValidationIssue, ValidationResult
from app.services.diff import build_diffs
from app.services.export import export_resume_bundle
from app.services.parsing import normalize_text, parse_jd_text, parse_resume_text, render_resume_text
from app.services.scoring import build_gap_analysis, score_resume_against_jd


def ingest_inputs(state: ResumeAgentState) -> ResumeAgentState:
    return {
        "resume_text": normalize_text(state["resume_text"]),
        "jd_text": normalize_text(state["jd_text"]),
        "source_docs": ["resume_text", "jd_text", *state.get("master_profile_docs", [])],
    }


def parse_resume(state: ResumeAgentState) -> ResumeAgentState:
    return {"parsed_resume": parse_resume_text(state["resume_text"])}


def parse_jd(state: ResumeAgentState) -> ResumeAgentState:
    return {"parsed_jd": parse_jd_text(state["jd_text"])}


def score_current_resume(state: ResumeAgentState) -> ResumeAgentState:
    score, coverage_report = score_resume_against_jd(state["parsed_resume"], state["parsed_jd"])
    return {
        "ats_score_before": score,
        "coverage_report": coverage_report,
    }


def gap_analysis(state: ResumeAgentState) -> ResumeAgentState:
    analysis = build_gap_analysis(
        parsed_resume=state["parsed_resume"],
        parsed_jd=state["parsed_jd"],
        coverage_report=state["coverage_report"],
    )
    return {"gap_analysis": analysis}


def retrieve_supporting_evidence(state: ResumeAgentState) -> ResumeAgentState:
    evidence = retrieve_evidence(
        gap_analysis=state.get("gap_analysis") or {},
        master_profile_docs=state.get("master_profile_docs", []),
        parsed_resume=state["parsed_resume"],
        parsed_jd=state["parsed_jd"],
    )
    return {"retrieved_evidence": evidence}


def evidence_sufficiency_check(state: ResumeAgentState) -> ResumeAgentState:
    evidence_keywords = {
        keyword.lower()
        for chunk in state.get("retrieved_evidence", [])
        for keyword in chunk.supports
    }
    unsupported = [
        skill
        for skill in state["parsed_jd"].must_have_skills
        if skill.lower() not in evidence_keywords and skill.lower() not in state["resume_text"].lower()
    ]
    review_required = bool(state.get("manual_review")) or not state.get("retrieved_evidence")
    if unsupported:
        review_required = True
    return {"review_required": review_required}


def build_rewrite_plan(state: ResumeAgentState) -> ResumeAgentState:
    analysis = state.get("gap_analysis") or {}
    parsed_jd = state["parsed_jd"]
    evidence_keywords = {
        keyword.lower()
        for chunk in state.get("retrieved_evidence", [])
        for keyword in chunk.supports
    }
    supported_keywords = [
        skill for skill in parsed_jd.must_have_skills if skill.lower() in evidence_keywords
    ]
    forbidden_keywords = [
        skill
        for skill in parsed_jd.must_have_skills
        if skill.lower() not in evidence_keywords and skill.lower() not in state["resume_text"].lower()
    ]
    actions: list[RewriteAction] = []

    if supported_keywords:
        actions.append(
            RewriteAction(
                target_section="summary",
                target_index=None,
                instruction="Refresh the summary to reflect the strongest supported JD overlap.",
                required_keywords=supported_keywords[:3],
                forbidden_keywords=forbidden_keywords,
                evidence_ids=[chunk.source_id for chunk in state.get("retrieved_evidence", [])[:3]],
            )
        )

    for company, bullet_index in analysis.get("weak_bullets", [])[:3]:
        actions.append(
            RewriteAction(
                target_section=company,
                target_index=bullet_index,
                instruction="Strengthen the bullet with action, impact, and supported JD language.",
                required_keywords=supported_keywords[:2],
                forbidden_keywords=forbidden_keywords,
                evidence_ids=[chunk.source_id for chunk in state.get("retrieved_evidence", [])[:2]],
            )
        )

    return {"rewrite_plan": RewritePlan(actions=actions)}


def rewrite_resume_sections(state: ResumeAgentState) -> ResumeAgentState:
    parsed_resume = deepcopy(state["parsed_resume"])
    parsed_jd = state["parsed_jd"]
    plan = state.get("rewrite_plan") or RewritePlan(actions=[])
    mode = state.get("rewrite_mode", "balanced")

    evidence_map = {chunk.source_id: chunk for chunk in state.get("retrieved_evidence", [])}

    for action in plan.actions:
        if action.target_section == "summary":
            parsed_resume.summary = _rewrite_summary(
                parsed_resume.summary,
                parsed_jd.title or "target role",
                action.required_keywords,
                mode,
            )
            continue

        for experience in parsed_resume.experience:
            if experience.company != action.target_section or action.target_index is None:
                continue
            if action.target_index >= len(experience.bullets):
                continue
            evidence_text = " ".join(
                evidence_map[evidence_id].text
                for evidence_id in action.evidence_ids
                if evidence_id in evidence_map
            )
            original = experience.bullets[action.target_index].text
            experience.bullets[action.target_index].text = _rewrite_bullet(
                original=original,
                required_keywords=action.required_keywords,
                evidence_text=evidence_text,
                mode=mode,
            )

    rendered = render_resume_text(parsed_resume)
    return {
        "rewritten_parsed_resume": parsed_resume,
        "rewritten_resume": rendered,
    }


def claim_validation(state: ResumeAgentState) -> ResumeAgentState:
    rewritten = state.get("rewritten_parsed_resume") or state["parsed_resume"]
    evidence_text = " ".join(chunk.text.lower() for chunk in state.get("retrieved_evidence", []))
    plan = state.get("rewrite_plan") or RewritePlan(actions=[])
    issues: list[ValidationIssue] = []

    for action in plan.actions:
        for keyword in action.forbidden_keywords:
            if keyword.lower() in state.get("rewritten_resume", "").lower():
                issues.append(
                    ValidationIssue(
                        bullet=action.target_section,
                        reason=f"Unsupported keyword detected in rewrite: {keyword}",
                    )
                )
        for keyword in action.required_keywords:
            if keyword.lower() not in evidence_text:
                issues.append(
                    ValidationIssue(
                        bullet=action.target_section,
                        reason=f"Keyword lacks evidence support: {keyword}",
                    )
                )

    validation = ValidationResult(passed=not issues, issues=issues)
    return {
        "validation_results": validation,
        "retry_count": state.get("retry_count", 0) + (0 if validation.passed else 1),
        "rewritten_parsed_resume": rewritten,
    }


def ats_rescore(state: ResumeAgentState) -> ResumeAgentState:
    rewritten_resume = state.get("rewritten_parsed_resume") or state["parsed_resume"]
    score, _ = score_resume_against_jd(rewritten_resume, state["parsed_jd"])
    return {"ats_score_after": score}


def diff_generator(state: ResumeAgentState) -> ResumeAgentState:
    diffs: list[BulletDiff] = build_diffs(
        original_resume=state["parsed_resume"],
        rewritten_resume=state.get("rewritten_parsed_resume") or state["parsed_resume"],
        rewrite_plan=state.get("rewrite_plan") or RewritePlan(actions=[]),
        evidence=state.get("retrieved_evidence", []),
    )
    return {"diffs": diffs}


def human_review_gate(state: ResumeAgentState) -> ResumeAgentState:
    review_required = state.get("review_required", False)
    if len(state.get("diffs", [])) > 4:
        review_required = True
    validation = state.get("validation_results")
    if validation and not validation.passed:
        review_required = True
    return {"review_required": review_required}


def export_resume(state: ResumeAgentState) -> ResumeAgentState:
    output_path = export_resume_bundle(
        parsed_resume=state.get("rewritten_parsed_resume") or state["parsed_resume"],
        original_resume=state["parsed_resume"],
        diffs=state.get("diffs", []),
    )
    return {"final_output_path": output_path}


def _rewrite_summary(
    summary: str | None,
    target_title: str,
    required_keywords: list[str],
    mode: str,
) -> str:
    base = summary or f"Candidate aligned with {target_title} opportunities."
    if not required_keywords:
        return base
    if mode == "conservative":
        return f"{base.rstrip('.')} with demonstrated experience in {', '.join(required_keywords)}."
    if mode == "aggressive":
        return (
            f"{base.rstrip('.')} Focused on {target_title.lower()} work across "
            f"{', '.join(required_keywords)} with evidence-backed delivery and business impact."
        )
    return f"{base.rstrip('.')} Strong overlap with {', '.join(required_keywords)}."


def _rewrite_bullet(
    *,
    original: str,
    required_keywords: list[str],
    evidence_text: str,
    mode: str,
) -> str:
    stronger = original
    replacements = {
        "worked on": "delivered",
        "helped": "supported",
        "responsible for": "owned",
    }
    for weak, strong in replacements.items():
        stronger = stronger.replace(weak, strong)

    additions: list[str] = []
    lower_evidence = evidence_text.lower()
    for keyword in required_keywords:
        if keyword.lower() in lower_evidence and keyword.lower() not in stronger.lower():
            additions.append(keyword)

    if additions:
        suffix = f" using {', '.join(additions)}"
        if mode == "aggressive":
            suffix += " to align delivery with target role requirements"
        stronger = stronger.rstrip(".") + suffix + "."

    return stronger
