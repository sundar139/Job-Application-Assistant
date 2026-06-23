import json
from pathlib import Path

import pytest

from app.models.cover_letter import CoverLetterContent
from app.models.resume import ResumeContent
from app.services.rendering.document_renderer import (
    render_cover_letter_document,
    render_resume_document,
)
from app.services.rendering.latex_compiler import detect_latex_compiler

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"


def _load_json(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_pdf_compilation_for_resume_and_cover_letter() -> None:
    compiler = detect_latex_compiler()
    if not compiler:
        pytest.skip("No LaTeX compiler installed (tectonic/pdflatex not found).")

    resume = ResumeContent.model_validate(_load_json("sample_resume_content.json"))
    resume_result = render_resume_document(resume, chat_id="compile-chat")
    assert resume_result.compile_result.success is True
    assert resume_result.artifact.page_count == 1

    cover = CoverLetterContent.model_validate(_load_json("sample_cover_letter_content.json"))
    cover_result = render_cover_letter_document(cover, chat_id="compile-chat")
    assert cover_result.compile_result.success is True
    assert cover_result.artifact.page_count == 1
