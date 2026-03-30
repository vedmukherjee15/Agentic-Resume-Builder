import json
from pathlib import Path

from app.schemas.resume import ParsedResume
from app.schemas.rewrite import BulletDiff
from app.services.parsing import render_resume_text

try:
    from docx import Document
except ImportError:  # pragma: no cover
    Document = None


OUTPUT_DIR = Path("data/resumes")


def export_resume_bundle(
    *,
    parsed_resume: ParsedResume,
    original_resume: ParsedResume,
    diffs: list[BulletDiff],
) -> str:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    text_path = OUTPUT_DIR / "tailored_resume.txt"
    json_path = OUTPUT_DIR / "tailored_resume.json"
    docx_path = OUTPUT_DIR / "tailored_resume.docx"

    text_path.write_text(render_resume_text(parsed_resume), encoding="utf-8")
    json_path.write_text(
        json.dumps(
            {
                "resume": parsed_resume.model_dump(),
                "original_resume": original_resume.model_dump(),
                "diffs": [diff.model_dump() for diff in diffs],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    if Document is not None:
        document = Document()
        for line in render_resume_text(parsed_resume).splitlines():
            document.add_paragraph(line)
        document.save(docx_path)

    return str(text_path.resolve())
