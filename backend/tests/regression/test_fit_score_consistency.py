import json
from pathlib import Path

from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.services.scoring.fit_scorer import generate_fit_report

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"


def _load_json(name: str):
    return json.loads((FIT_FIXTURES / name).read_text(encoding="utf-8"))


def _high_fit_report():
    return generate_fit_report(
        job_description=JDExtraction.model_validate(_load_json("high_fit_jd.json")),
        profile=ProfileExtraction.model_validate(_load_json("high_fit_profile.json")),
        projects=[
            ProjectExtraction.model_validate(item)
            for item in _load_json("high_fit_projects.json")
        ],
        experience=[
            ExperienceRoleExtraction.model_validate(item)
            for item in _load_json("high_fit_experience.json")
        ],
    )


def test_weighted_score_is_consistent() -> None:
    report = _high_fit_report()
    assert round(sum(item.weight for item in report.dimension_scores), 2) == 100.0
    assert (
        abs(sum(item.weighted_score for item in report.dimension_scores) - report.overall_score)
        <= 0.2
    )


def test_high_fit_scoring_is_deterministic() -> None:
    first = _high_fit_report()
    second = _high_fit_report()

    assert first.overall_score == second.overall_score
    assert first.score_band == second.score_band
    assert first.recommendation == second.recommendation