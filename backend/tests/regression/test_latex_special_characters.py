import json
from pathlib import Path

from app.services.rendering.latex_escape import escape_latex_text

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"


def _load_json(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_special_character_escape_regression() -> None:
    samples = _load_json("sample_special_characters_content.json")["text_samples"]
    escaped = {key: escape_latex_text(value) for key, value in samples.items()}
    assert escaped["ampersand"] == "Pond \\& Company"
    assert escaped["percent"] == "100\\% success"
    assert escaped["underscore"] == "Python\\_Repo"
