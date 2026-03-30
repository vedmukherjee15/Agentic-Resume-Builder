from pydantic import BaseModel, Field


class EvidenceChunk(BaseModel):
    source_id: str
    source_type: str
    text: str
    relevance_score: float
    supports: list[str] = Field(default_factory=list)
