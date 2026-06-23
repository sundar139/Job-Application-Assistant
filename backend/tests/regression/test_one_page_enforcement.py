import json
from pathlib import Path

from app.models.resume import ResumeContent
from app.services.rendering.one_page_enforcer import compact_resume_content_for_one_page

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"


def _load_json(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_one_page_enforcement_records_warnings() -> None:
    content = ResumeContent.model_validate(_load_json("sample_resume_content.json"))
    content.projects[0].bullets.append("Additional verbose bullet for compaction")
    content.projects[1].bullets.append("Additional verbose bullet for compaction")
    _, warnings = compact_resume_content_for_one_page(content)
    assert warnings
