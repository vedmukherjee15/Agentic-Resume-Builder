from app.schemas.jd import ParsedJD
from app.schemas.resume import ParsedResume
from app.schemas.rewrite import CoverageReport


WEAK_PHRASES = ("worked on", "helped", "responsible for", "assisted", "involved in")


def score_resume_against_jd(parsed_resume: ParsedResume, parsed_jd: ParsedJD) -> tuple[int, CoverageReport]:
    resume_text = _resume_text(parsed_resume)
    matched_keywords = [keyword for keyword in parsed_jd.keywords if keyword.lower() in resume_text]
    must_have_matches = [
        skill for skill in parsed_jd.must_have_skills if skill.lower() in resume_text
    ]
    weak_bullets = _weak_bullet_indices(parsed_resume)

    keyword_coverage = _percentage(len(matched_keywords), len(parsed_jd.keywords))
    must_have_coverage = _percentage(len(must_have_matches), len(parsed_jd.must_have_skills))
    weak_ratio = _percentage(len(weak_bullets), _total_bullets(parsed_resume))

    score = round((keyword_coverage * 0.45) + (must_have_coverage * 0.45) + ((100 - weak_ratio) * 0.10))
    report = CoverageReport(
        keyword_coverage_pct=keyword_coverage,
        must_have_coverage_pct=must_have_coverage,
        weak_bullet_ratio_pct=weak_ratio,
        missing_keywords=[keyword for keyword in parsed_jd.keywords if keyword.lower() not in resume_text],
    )
    return score, report


def build_gap_analysis(
    *,
    parsed_resume: ParsedResume,
    parsed_jd: ParsedJD,
    coverage_report: CoverageReport,
) -> dict[str, object]:
    resume_text = _resume_text(parsed_resume)
    missing_keywords = [keyword for keyword in parsed_jd.keywords if keyword.lower() not in resume_text]
    resume_keywords = set(token.lower() for token in parsed_resume.skills)
    unsupported_keywords = [
        keyword
        for keyword in parsed_jd.must_have_skills
        if keyword.lower() not in resume_text and keyword.lower() not in resume_keywords
    ]
    weak_bullets = _weak_bullet_indices(parsed_resume)

    return {
        "missing_keywords": missing_keywords,
        "unsupported_keywords": unsupported_keywords,
        "weak_bullets": weak_bullets,
        "coverage_report": coverage_report.model_dump(),
    }


def _weak_bullet_indices(parsed_resume: ParsedResume) -> list[tuple[str, int]]:
    weak: list[tuple[str, int]] = []
    for experience in parsed_resume.experience:
        for index, bullet in enumerate(experience.bullets):
            lower = bullet.text.lower()
            if any(phrase in lower for phrase in WEAK_PHRASES) or not bullet.metrics:
                weak.append((experience.company, index))
    return weak


def _total_bullets(parsed_resume: ParsedResume) -> int:
    return sum(len(entry.bullets) for entry in parsed_resume.experience) or 1


def _resume_text(parsed_resume: ParsedResume) -> str:
    parts = [parsed_resume.summary or "", " ".join(parsed_resume.skills)]
    for experience in parsed_resume.experience:
        parts.extend(bullet.text for bullet in experience.bullets)
    for project in parsed_resume.projects:
        parts.extend(bullet.text for bullet in project.bullets)
    return " ".join(parts).lower()


def _percentage(numerator: int, denominator: int) -> int:
    if denominator <= 0:
        return 0
    return round((numerator / denominator) * 100)
