import json
from pathlib import Path

from app.models.cover_letter import CoverLetterGenerationRequest
from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent
from app.services.cover_letter.cover_letter_generator import generate_cover_letter_content

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load_json(name: str):
    return json.loads((RESUME_FIXTURES / name).read_text(encoding="utf-8"))


def _request(allowed: bool = True) -> CoverLetterGenerationRequest:
    fit_payload = _load_json("sample_allowed_fit_report.json")
    if not allowed:
        fit_payload = _load_json("sample_low_fit_report.json")

    sources = _load_json("sample_resume_sources.json")
    resume_payload = _load_json("sample_resume_with_fake_github.json")
    resume_payload["projects"][0]["github_url"] = "https://github.com/example/claims-triage-copilot"

    return CoverLetterGenerationRequest(
        fit_report=FitReport.model_validate(fit_payload),
        job_description=JDExtraction.model_validate(sources["job_description"]),
        resume_content=ResumeContent.model_validate(resume_payload),
        profile=ProfileExtraction.model_validate(sources["profile"]),
        projects=[ProjectExtraction.model_validate(item) for item in sources["projects"]],
        experience=[
            ExperienceRoleExtraction.model_validate(item)
            for item in sources["experience"]
        ],
    )


def test_allowed_fit_generates_cover_letter_json() -> None:
    response = generate_cover_letter_content(_request(allowed=True))
    assert response.blocked is False
    assert response.cover_letter_content is not None
    assert response.validation_result is not None


def test_low_fit_blocks_cover_letter_generation() -> None:
    response = generate_cover_letter_content(_request(allowed=False))
    assert response.blocked is True
    assert response.cover_letter_content is None


def test_selected_projects_match_resume_exactly() -> None:
    request = _request(allowed=True)
    response = generate_cover_letter_content(request)
    assert response.cover_letter_content is not None

    resume_names = [item.name for item in request.resume_content.projects]
    assert response.cover_letter_content.selected_project_names == resume_names


def test_no_unsupported_company_address_is_invented() -> None:
    response = generate_cover_letter_content(_request(allowed=True))
    assert response.cover_letter_content is not None
    assert response.cover_letter_content.recipient.company_address is None
