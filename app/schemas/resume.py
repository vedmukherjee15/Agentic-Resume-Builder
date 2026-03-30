from pydantic import BaseModel, Field


class ResumeBullet(BaseModel):
    text: str
    metrics: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class ExperienceEntry(BaseModel):
    company: str
    role: str
    start_date: str | None = None
    end_date: str | None = None
    bullets: list[ResumeBullet] = Field(default_factory=list)


class ProjectEntry(BaseModel):
    name: str
    bullets: list[ResumeBullet] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class EducationEntry(BaseModel):
    institution: str
    degree: str | None = None
    details: list[str] = Field(default_factory=list)


class ParsedResume(BaseModel):
    name: str | None = None
    summary: str | None = None
    skills: list[str] = Field(default_factory=list)
    experience: list[ExperienceEntry] = Field(default_factory=list)
    projects: list[ProjectEntry] = Field(default_factory=list)
    education: list[EducationEntry] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
