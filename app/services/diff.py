from app.schemas.evidence import EvidenceChunk
from app.schemas.resume import ParsedResume
from app.schemas.rewrite import BulletDiff, RewritePlan


def build_diffs(
    *,
    original_resume: ParsedResume,
    rewritten_resume: ParsedResume,
    rewrite_plan: RewritePlan,
    evidence: list[EvidenceChunk],
) -> list[BulletDiff]:
    evidence_ids = [chunk.source_id for chunk in evidence]
    diffs: list[BulletDiff] = []

    if (original_resume.summary or "") != (rewritten_resume.summary or ""):
        diffs.append(
            BulletDiff(
                section="summary",
                original=original_resume.summary or "",
                updated=rewritten_resume.summary or "",
                reason="Summary aligned to supported JD keywords.",
                evidence_source_ids=evidence_ids[:3],
            )
        )

    for original_entry, rewritten_entry in zip(original_resume.experience, rewritten_resume.experience):
        for index, (original_bullet, rewritten_bullet) in enumerate(
            zip(original_entry.bullets, rewritten_entry.bullets)
        ):
            if original_bullet.text == rewritten_bullet.text:
                continue
            action = next(
                (
                    item
                    for item in rewrite_plan.actions
                    if item.target_section == original_entry.company and item.target_index == index
                ),
                None,
            )
            diffs.append(
                BulletDiff(
                    section=original_entry.company,
                    original=original_bullet.text,
                    updated=rewritten_bullet.text,
                    reason=action.instruction if action else "Targeted bullet rewrite.",
                    evidence_source_ids=action.evidence_ids if action else evidence_ids[:2],
                )
            )
    return diffs
