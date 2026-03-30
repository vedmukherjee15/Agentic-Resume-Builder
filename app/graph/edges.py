from app.graph.state import ResumeAgentState


def route_after_evidence_check(state: ResumeAgentState) -> str:
    if state.get("retrieved_evidence"):
        return "build_rewrite_plan"
    return "human_review_gate"


def route_after_claim_validation(state: ResumeAgentState) -> str:
    validation = state.get("validation_results")
    if validation and validation.passed:
        return "ats_rescore"
    if state.get("retry_count", 0) < 1:
        return "rewrite_resume_sections"
    return "human_review_gate"


def route_after_review_gate(state: ResumeAgentState) -> str:
    if state.get("review_required", False):
        return "end"
    return "export_resume"
