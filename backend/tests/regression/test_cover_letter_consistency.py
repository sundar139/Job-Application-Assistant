import json
from pathlib import Path

from app.models.cover_letter import CoverLetterContent
from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent
from app.services.cover_letter.cover_letter_validator import validate_cover_letter_against_sources

FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "rendering"
RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load_json(path: Path, name: str):
    return json.loads((path / name).read_text(encoding="utf-8"))


def test_cover_letter_projects_match_resume_and_fake_project_rejected() -> None:
    resume = ResumeContent.model_validate(_load_json(FIXTURES, "sample_resume_content.json"))
    cover = CoverLetterContent.model_validate(
        _load_json(FIXTURES, "sample_cover_letter_with_fake_project.json")
    )

    sources = _load_json(RESUME_FIXTURES, "sample_resume_sources.json")
    result = validate_cover_letter_against_sources(
        cover,
        job_description=JDExtraction.model_validate(sources["job_description"]),
        resume_content=resume,
        profile=ProfileExtraction.model_validate(sources["profile"]),
        projects=[ProjectExtraction.model_validate(item) for item in sources["projects"]],
        experience=[
            ExperienceRoleExtraction.model_validate(item)
            for item in sources["experience"]
        ],
    )
    assert any(
        check.check_id == "projects_match_resume_selection" and check.status == "fail"
        for check in result.checks
    )
