from typing import Literal, TypedDict

from app.schemas.evidence import EvidenceChunk
from app.schemas.jd import ParsedJD
from app.schemas.resume import ParsedResume
from app.schemas.rewrite import BulletDiff, CoverageReport, RewritePlan, ValidationResult


RewriteMode = Literal["conservative", "balanced", "aggressive"]


class ResumeAgentState(TypedDict, total=False):
    resume_text: str
    jd_text: str
    master_profile_docs: list[str]
    source_docs: list[str]
    rewrite_mode: RewriteMode
    manual_review: bool
    parsed_resume: ParsedResume | None
    rewritten_parsed_resume: ParsedResume | None
    parsed_jd: ParsedJD | None
    gap_analysis: dict[str, object] | None
    retrieved_evidence: list[EvidenceChunk]
    rewrite_plan: RewritePlan | None
    rewritten_resume: str | None
    validation_results: ValidationResult | None
    coverage_report: CoverageReport | None
    ats_score_before: int | None
    ats_score_after: int | None
    diffs: list[BulletDiff]
    final_output_path: str | None
    review_required: bool
    retry_count: int


def build_initial_state(
    *,
    resume_text: str,
    jd_text: str,
    master_profile_docs: list[str] | None = None,
    rewrite_mode: RewriteMode = "balanced",
    manual_review: bool = False,
) -> ResumeAgentState:
    return ResumeAgentState(
        resume_text=resume_text,
        jd_text=jd_text,
        master_profile_docs=master_profile_docs or [],
        source_docs=[],
        rewrite_mode=rewrite_mode,
        manual_review=manual_review,
        parsed_resume=None,
        rewritten_parsed_resume=None,
        parsed_jd=None,
        gap_analysis=None,
        retrieved_evidence=[],
        rewrite_plan=None,
        rewritten_resume=None,
        validation_results=None,
        coverage_report=None,
        ats_score_before=None,
        ats_score_after=None,
        diffs=[],
        final_output_path=None,
        review_required=False,
        retry_count=0,
    )
