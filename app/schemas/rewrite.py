from pydantic import BaseModel, Field


class CoverageReport(BaseModel):
    keyword_coverage_pct: int
    must_have_coverage_pct: int
    weak_bullet_ratio_pct: int
    missing_keywords: list[str] = Field(default_factory=list)


class RewriteAction(BaseModel):
    target_section: str
    target_index: int | None = None
    instruction: str
    required_keywords: list[str] = Field(default_factory=list)
    forbidden_keywords: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)


class RewritePlan(BaseModel):
    actions: list[RewriteAction] = Field(default_factory=list)


class ValidationIssue(BaseModel):
    bullet: str
    reason: str


class ValidationResult(BaseModel):
    passed: bool
    issues: list[ValidationIssue] = Field(default_factory=list)


class BulletDiff(BaseModel):
    section: str
    original: str
    updated: str
    reason: str
    evidence_source_ids: list[str] = Field(default_factory=list)
