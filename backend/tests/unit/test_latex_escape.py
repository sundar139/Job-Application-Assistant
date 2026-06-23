import json
from pathlib import Path

from app.services.rendering.latex_escape import escape_latex_text, render_href

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"


def _load_json(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_all_special_characters_escape() -> None:
    samples = _load_json("sample_special_characters_content.json")["text_samples"]
    assert escape_latex_text(samples["ampersand"]) == "Pond \\& Company"
    assert escape_latex_text(samples["percent"]) == "100\\% success"
    assert escape_latex_text(samples["dollar"]) == "\\$5000 budget"
    assert escape_latex_text(samples["hash"]) == "Issue \\#42"
    assert escape_latex_text(samples["underscore"]) == "Python\\_Repo"
    assert escape_latex_text(samples["lbrace"]) == "\\{alpha\\}"
    assert escape_latex_text(samples["rbrace"]) == "beta\\}"
    assert escape_latex_text(samples["tilde"]) == "home\\textasciitilde{}user"
    assert escape_latex_text(samples["caret"]) == "2\\textasciicircum{}10"
    assert "\\textbackslash{}" in escape_latex_text(samples["backslash"])


def test_href_url_not_corrupted() -> None:
    url = _load_json("sample_special_characters_content.json")["url"]
    href = render_href(url, "Repository")
    assert "https://github.com/user/repo_name" in href
    assert "\\_" not in href.split("{")[1]
