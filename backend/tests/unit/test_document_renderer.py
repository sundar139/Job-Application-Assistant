import json
from pathlib import Path

from app.models.cover_letter import CoverLetterContent
from app.models.resume import ResumeContent
from app.services.rendering.document_renderer import (
    render_cover_letter_document,
    render_resume_document,
)

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"


def _load_json(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_resume_renderer_produces_tex_result() -> None:
    content = ResumeContent.model_validate(_load_json("sample_resume_content.json"))
    result = render_resume_document(content, chat_id="chat-test")
    assert result.artifact.tex_path


def test_cover_letter_renderer_produces_tex_result() -> None:
    content = CoverLetterContent.model_validate(_load_json("sample_cover_letter_content.json"))
    result = render_cover_letter_document(content, chat_id="chat-test")
    assert result.artifact.tex_path
