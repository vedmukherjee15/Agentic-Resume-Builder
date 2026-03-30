from app.schemas.evidence import EvidenceChunk
from app.schemas.jd import ParsedJD
from app.schemas.resume import ParsedResume


def retrieve_evidence(
    *,
    gap_analysis: dict[str, object],
    master_profile_docs: list[str],
    parsed_resume: ParsedResume,
    parsed_jd: ParsedJD,
) -> list[EvidenceChunk]:
    keywords = [
        *parsed_jd.must_have_skills,
        *parsed_jd.preferred_skills,
        *gap_analysis.get("missing_keywords", []),
    ]
    deduped_keywords = list(dict.fromkeys(keyword.lower() for keyword in keywords))

    evidence: list[EvidenceChunk] = []
    for index, doc in enumerate(master_profile_docs):
        lower_doc = doc.lower()
        supports = [keyword for keyword in deduped_keywords if keyword in lower_doc]
        if not supports:
            continue
        evidence.append(
            EvidenceChunk(
                source_id=f"profile-{index}",
                source_type="master_profile",
                text=doc,
                relevance_score=min(1.0, 0.2 * len(supports)),
                supports=supports,
            )
        )

    if evidence:
        return sorted(evidence, key=lambda chunk: chunk.relevance_score, reverse=True)

    fallback_supports = [skill.lower() for skill in parsed_resume.skills if skill.lower() in deduped_keywords]
    if fallback_supports:
        evidence.append(
            EvidenceChunk(
                source_id="resume-fallback",
                source_type="resume",
                text=parsed_resume.summary or "Existing resume content",
                relevance_score=0.2,
                supports=fallback_supports,
            )
        )
    return evidence
