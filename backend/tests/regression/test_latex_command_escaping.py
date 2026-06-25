"""Regression guard: resume section LaTeX must use single-backslash commands.

A double-escaping bug previously emitted ``\\\\textbf`` (two backslashes) and
literal ``\\n`` sequences for every experience/project/skill entry. The header
rendered correctly from the template, so the only check that would have caught
this was the real PDF compile -- which was skipped on machines without a LaTeX
compiler. This test reproduces the defect without needing a compiler by
inspecting the rendered ``.tex`` string directly.
"""

import json
from pathlib import Path

from app.models.resume import ResumeContent
from app.services.rendering.document_renderer import (
    _common_header_values,
    _render_with_template,
    _resume_sections,
)

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"

# Two-backslash command tokens that must never reach the LaTeX compiler.
FORBIDDEN_SEQUENCES = (
    "\\\\textbf",
    "\\\\begin{itemize}",
    "\\\\end{itemize}",
    "\\\\item",
    "\\n",  # literal backslash-n, never a valid LaTeX control sequence
)

REQUIRED_SEQUENCES = (
    "\\textbf{",
    "\\begin{itemize}",
    "\\item ",
    "\\end{itemize}",
)


def _load_resume() -> ResumeContent:
    payload = json.loads((FIXTURES / "sample_resume_content.json").read_text(encoding="utf-8"))
    return ResumeContent.model_validate(payload)


def test_resume_sections_use_single_backslash_commands() -> None:
    sections = _resume_sections(_load_resume())
    body = "\n".join(sections.values())

    for forbidden in FORBIDDEN_SEQUENCES:
        assert forbidden not in body, f"double-escaped LaTeX leaked into output: {forbidden!r}"

    for required in REQUIRED_SEQUENCES:
        assert required in body, f"expected LaTeX command missing from output: {required!r}"


def test_rendered_resume_tex_compiles_without_orphan_line_break() -> None:
    content = _load_resume()
    values = _common_header_values(
        full_name=content.header.full_name,
        email=content.header.email,
    )
    values.update(_resume_sections(content))
    tex, errors = _render_with_template("resume_template.placeholder.tex", values)

    assert not errors
    # A section that begins with ``\\`` triggers "There's no line here to end".
    assert "{{EXPERIENCE_SECTION}}" not in tex
    assert "\n\\\\textbf" not in tex
    assert "\\\\begin{itemize}" not in tex
