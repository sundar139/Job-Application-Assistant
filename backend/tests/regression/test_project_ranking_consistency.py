import json
from pathlib import Path

from app.models.jd import JDExtraction
from app.models.project import ProjectExtraction
from app.services.scoring.project_relevance import score_project_relevance

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"


def _load_json(name: str):
    return json.loads((FIT_FIXTURES / name).read_text(encoding="utf-8"))


def test_project_ranking_is_deterministic() -> None:
    jd = JDExtraction.model_validate(_load_json("high_fit_jd.json"))
    projects = [
        ProjectExtraction.model_validate(item)
        for item in _load_json("high_fit_projects.json")
    ]

    first, _ = score_project_relevance(jd, projects)
    second, _ = score_project_relevance(jd, projects)

    assert [item.project_name for item in first] == [item.project_name for item in second]
    assert [item.overall_score for item in first] == [item.overall_score for item in second]