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


def test_low_fit_report_blocks_generation() -> None:
    report = generate_fit_report(
        job_description=JDExtraction.model_validate(_load_json("low_fit_jd.json")),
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

    assert report.overall_score < 60.0
    assert report.score_band == "low_fit"
    assert report.resume_generation_allowed is False
    assert report.cover_letter_generation_allowed is False
    assert report.top_project_candidates == []
    assert any("blocks resume" in warning.lower() for warning in report.warnings)