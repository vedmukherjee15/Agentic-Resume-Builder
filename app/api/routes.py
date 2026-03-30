from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.graph.builder import run_resume_agent
from app.schemas.rewrite import BulletDiff, ValidationResult


class OptimizeResumeRequest(BaseModel):
    resume_text: str = Field(min_length=1)
    jd_text: str = Field(min_length=1)
    master_profile_docs: list[str] = Field(default_factory=list)
    rewrite_mode: Literal["conservative", "balanced", "aggressive"] = "balanced"
    manual_review: bool = False


class OptimizeResumeResponse(BaseModel):
    rewritten_resume: str | None = None
    ats_score_before: int | None = None
    ats_score_after: int | None = None
    review_required: bool = False
    final_output_path: str | None = None
    diffs: list[BulletDiff] = Field(default_factory=list)
    validation_results: ValidationResult | None = None


router = APIRouter(prefix="/api/v1", tags=["resume-agent"])


@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/optimize", response_model=OptimizeResumeResponse)
def optimize_resume(payload: OptimizeResumeRequest) -> OptimizeResumeResponse:
    state = run_resume_agent(
        resume_text=payload.resume_text,
        jd_text=payload.jd_text,
        master_profile_docs=payload.master_profile_docs,
        rewrite_mode=payload.rewrite_mode,
        manual_review=payload.manual_review,
    )
    return OptimizeResumeResponse(
        rewritten_resume=state.get("rewritten_resume"),
        ats_score_before=state.get("ats_score_before"),
        ats_score_after=state.get("ats_score_after"),
        review_required=state.get("review_required", False),
        final_output_path=state.get("final_output_path"),
        diffs=state.get("diffs", []),
        validation_results=state.get("validation_results"),
    )
