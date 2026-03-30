import re

from app.schemas.jd import ParsedJD
from app.schemas.resume import EducationEntry, ExperienceEntry, ParsedResume, ProjectEntry, ResumeBullet


SECTION_ALIASES = {
    "summary": "summary",
    "professional summary": "summary",
    "skills": "skills",
    "technical skills": "skills",
    "experience": "experience",
    "work experience": "experience",
    "projects": "projects",
    "education": "education",
    "certifications": "certifications",
}


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_resume_text(text: str) -> ParsedResume:
    lines = [line.strip() for line in normalize_text(text).splitlines() if line.strip()]
    sections = _split_sections(lines)

    skills = _parse_csv_list(sections.get("skills", []))
    experience = _parse_experience(sections.get("experience", []))
    projects = _parse_projects(sections.get("projects", []))
    education = _parse_education(sections.get("education", []))
    certifications = _parse_csv_list(sections.get("certifications", []))

    name = lines[0] if lines else None
    summary_lines = sections.get("summary", [])
    summary = " ".join(summary_lines) if summary_lines else None

    return ParsedResume(
        name=name,
        summary=summary,
        skills=skills,
        experience=experience,
        projects=projects,
        education=education,
        certifications=certifications,
    )


def parse_jd_text(text: str) -> ParsedJD:
    normalized = normalize_text(text)
    lower_text = normalized.lower()
    skill_bank = [
        "python",
        "sql",
        "tableau",
        "power bi",
        "excel",
        "dashboarding",
        "stakeholder management",
        "communication",
        "experimentation",
        "a/b testing",
        "airflow",
        "etl",
        "analytics",
        "machine learning",
    ]
    matched_skills = [skill.title() if skill != "sql" else "SQL" for skill in skill_bank if skill in lower_text]
    responsibilities = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", normalized)
        if any(word in sentence.lower() for word in ["build", "analyze", "partner", "develop", "deliver"])
    ][:5]
    title = _infer_title(lower_text)
    seniority = next(
        (
            label
            for label in ["intern", "junior", "associate", "senior", "lead", "manager", "staff"]
            if label in lower_text
        ),
        None,
    )

    must_have_skills = matched_skills[: min(5, len(matched_skills))]
    preferred_skills = matched_skills[min(5, len(matched_skills)) :]
    keywords = list(dict.fromkeys(matched_skills + ([title] if title else [])))
    return ParsedJD(
        title=title,
        must_have_skills=must_have_skills,
        preferred_skills=preferred_skills,
        responsibilities=responsibilities,
        keywords=keywords,
        seniority=seniority.title() if seniority else None,
    )


def render_resume_text(resume: ParsedResume) -> str:
    parts: list[str] = []
    if resume.name:
        parts.append(resume.name)
    if resume.summary:
        parts.extend(["", "SUMMARY", resume.summary])
    if resume.skills:
        parts.extend(["", "SKILLS", ", ".join(resume.skills)])
    if resume.experience:
        parts.append("")
        parts.append("EXPERIENCE")
        for entry in resume.experience:
            parts.append(f"{entry.company} | {entry.role}")
            for bullet in entry.bullets:
                parts.append(f"- {bullet.text}")
    if resume.projects:
        parts.append("")
        parts.append("PROJECTS")
        for project in resume.projects:
            parts.append(project.name)
            for bullet in project.bullets:
                parts.append(f"- {bullet.text}")
    if resume.education:
        parts.append("")
        parts.append("EDUCATION")
        for item in resume.education:
            degree = f" | {item.degree}" if item.degree else ""
            parts.append(f"{item.institution}{degree}")
            for detail in item.details:
                parts.append(f"- {detail}")
    if resume.certifications:
        parts.extend(["", "CERTIFICATIONS", ", ".join(resume.certifications)])
    return "\n".join(parts).strip()


def _split_sections(lines: list[str]) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current = "header"
    for line in lines:
        section_key = SECTION_ALIASES.get(line.lower())
        if section_key:
            current = section_key
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return sections


def _parse_csv_list(lines: list[str]) -> list[str]:
    if not lines:
        return []
    joined = ", ".join(lines)
    items = [item.strip(" -•") for item in re.split(r",|\||;", joined) if item.strip(" -•")]
    return list(dict.fromkeys(items))


def _parse_experience(lines: list[str]) -> list[ExperienceEntry]:
    entries: list[ExperienceEntry] = []
    current: ExperienceEntry | None = None
    for line in lines:
        if line.startswith("-") or line.startswith("•"):
            if current is None:
                continue
            bullet_text = line.lstrip("-• ").strip()
            current.bullets.append(
                ResumeBullet(
                    text=bullet_text,
                    metrics=_extract_metrics(bullet_text),
                    technologies=_extract_keywords(bullet_text),
                )
            )
            continue
        if "|" in line:
            company, role = [part.strip() for part in line.split("|", maxsplit=1)]
        else:
            company, role = line, "Role"
        current = ExperienceEntry(company=company, role=role, bullets=[])
        entries.append(current)
    return entries


def _parse_projects(lines: list[str]) -> list[ProjectEntry]:
    projects: list[ProjectEntry] = []
    current: ProjectEntry | None = None
    for line in lines:
        if line.startswith("-") or line.startswith("•"):
            if current is None:
                continue
            bullet_text = line.lstrip("-• ").strip()
            current.bullets.append(
                ResumeBullet(
                    text=bullet_text,
                    metrics=_extract_metrics(bullet_text),
                    technologies=_extract_keywords(bullet_text),
                )
            )
            continue
        current = ProjectEntry(name=line, bullets=[], technologies=[])
        projects.append(current)
    return projects


def _parse_education(lines: list[str]) -> list[EducationEntry]:
    items: list[EducationEntry] = []
    current: EducationEntry | None = None
    for line in lines:
        if line.startswith("-") or line.startswith("•"):
            if current is None:
                continue
            current.details.append(line.lstrip("-• ").strip())
            continue
        if "|" in line:
            institution, degree = [part.strip() for part in line.split("|", maxsplit=1)]
        else:
            institution, degree = line, None
        current = EducationEntry(institution=institution, degree=degree, details=[])
        items.append(current)
    return items


def _extract_metrics(text: str) -> list[str]:
    return re.findall(r"\b\d+(?:\.\d+)?%?|\$\d+(?:,\d{3})*(?:\.\d+)?\b", text)


def _extract_keywords(text: str) -> list[str]:
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9+/.-]*", text)
    keywords = [
        token
        for token in tokens
        if len(token) > 2 and token.lower() not in {"with", "from", "that", "and", "for"}
    ]
    return list(dict.fromkeys(keywords))


def _infer_title(lower_text: str) -> str | None:
    title_markers = [
        "data analyst",
        "business analyst",
        "data scientist",
        "machine learning engineer",
        "product analyst",
        "software engineer",
    ]
    for marker in title_markers:
        if marker in lower_text:
            return marker.title()
    return None
