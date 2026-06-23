import json
from pathlib import Path

from app.models.resume import ResumeContent
from app.services.rendering.document_renderer import render_resume_document

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"


def _load_json(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_render_artifact_paths_are_under_generated_directory() -> None:
    content = ResumeContent.model_validate(_load_json("sample_resume_content.json"))
    result = render_resume_document(content, chat_id="chat-persist")
    normalized = result.artifact.tex_path.replace("\\", "/").lower()
    assert "/data/generated/applications/" in normalized


def test_no_pdf_path_when_compile_fails_or_compiler_missing() -> None:
    content = ResumeContent.model_validate(_load_json("sample_resume_content.json"))
    result = render_resume_document(content, chat_id="chat-persist")
    if result.compile_result.success is False:
        assert result.artifact.pdf_path is None or result.compile_result.pdf_path is None
