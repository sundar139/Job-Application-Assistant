import json
from pathlib import Path

from app.services.rendering.template_loader import LATEX_TEMPLATE_DIR, load_template

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"


def _load_json(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_templates_exist() -> None:
    assert (LATEX_TEMPLATE_DIR / "resume_template.tex").exists()
    assert (LATEX_TEMPLATE_DIR / "cover_letter_template.tex").exists()
    assert (LATEX_TEMPLATE_DIR / "resume_template.placeholder.tex").exists()
    assert (LATEX_TEMPLATE_DIR / "cover_letter_template.placeholder.tex").exists()


def test_placeholder_templates_contain_required_placeholders() -> None:
    resume_template = load_template("resume_template.placeholder.tex")
    cover_template = load_template("cover_letter_template.placeholder.tex")

    for placeholder in _load_json(
        "expected_resume_placeholders.json"
    )["required_placeholders"]:
        assert f"{{{{{placeholder}}}}}" in resume_template

    for placeholder in _load_json(
        "expected_cover_letter_placeholders.json"
    )["required_placeholders"]:
        assert f"{{{{{placeholder}}}}}" in cover_template


def test_canonical_templates_do_not_include_placeholder_tokens() -> None:
    resume_canonical = load_template("resume_template.tex")
    cover_canonical = load_template("cover_letter_template.tex")

    assert "{{" not in resume_canonical
    assert "{{" not in cover_canonical


def test_placeholder_templates_preserve_preamble_markers() -> None:
    resume_template = load_template("resume_template.placeholder.tex")
    cover_template = load_template("cover_letter_template.placeholder.tex")

    for marker in ("\\documentclass", "\\usepackage", "\\begin{document}"):
        assert marker in resume_template
        assert marker in cover_template


def test_templates_do_not_contain_phase_or_step_wording() -> None:
    for name in (
        "resume_template.tex",
        "cover_letter_template.tex",
        "resume_template.placeholder.tex",
        "cover_letter_template.placeholder.tex",
    ):
        content = load_template(name).lower()
        assert "phase" not in content
        assert "step" not in content
