import json
from pathlib import Path

from app.models.cover_letter import CoverLetterContent
from app.models.resume import ResumeContent
from app.services.rendering.one_page_enforcer import (
    compact_cover_letter_for_one_page,
    compact_resume_content_for_one_page,
)

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"


def _load_json(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_resume_compaction_adds_warnings() -> None:
    content = ResumeContent.model_validate(_load_json("sample_resume_content.json"))
    content.projects[0].bullets.append("Additional verbose bullet for compaction")
    content.projects[1].bullets.append("Additional verbose bullet for compaction")
    compacted, warnings = compact_resume_content_for_one_page(content)
    assert warnings
    assert len(compacted.projects[0].bullets) == 1


def test_cover_letter_compaction_adds_warnings() -> None:
    content = CoverLetterContent.model_validate(_load_json("sample_cover_letter_content.json"))
    compacted, warnings = compact_cover_letter_for_one_page(content)
    assert warnings
    assert len(compacted.project_alignment_paragraph) <= (
        len(content.project_alignment_paragraph) + 1
    )
