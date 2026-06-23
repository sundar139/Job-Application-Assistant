import json
from pathlib import Path

import pytest

from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent, ResumeGenerationRequest
from app.services.resume.resume_generator import generate_resume_content

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load_json(name: str):
    return json.loads((RESUME_FIXTURES / name).read_text(encoding="utf-8"))


def _request() -> ResumeGenerationRequest:
    sources = _load_json("sample_resume_sources.json")
    return ResumeGenerationRequest(
        fit_report=FitReport.model_validate(_load_json("sample_allowed_fit_report.json")),
        job_description=JDExtraction.model_validate(sources["job_description"]),
        profile=ProfileExtraction.model_validate(sources["profile"]),
        projects=[ProjectExtraction.model_validate(item) for item in sources["projects"]],
        experience=[
            ExperienceRoleExtraction.model_validate(item)
            for item in sources["experience"]
        ],
    )


def _normalized_resume_payload() -> dict:
    response = generate_resume_content(_request())
    assert response.blocked is False
    assert response.resume_content is not None
    payload = response.resume_content.model_dump(mode="json")
    payload.pop("generated_at", None)
    return payload


def test_generator_returns_expected_project_and_bullet_counts() -> None:
    payload = _normalized_resume_payload()
    expected = _load_json("sample_resume_content.expected.json")

    assert len(payload["projects"]) == 4 == expected["project_count"]
    assert [item["name"] for item in payload["projects"]] == expected["project_names"]
    assert [len(item["bullets"]) for item in payload["projects"]] == expected[
        "project_bullet_counts"
    ]

    counts = {item["title"]: len(item["bullets"]) for item in payload["experience"]}
    assert counts["Research Assistant"] == 3
    for title, count in counts.items():
        if title != "Research Assistant":
            assert count == 2


def test_repeated_generation_is_deterministic_on_same_input() -> None:
    first = _normalized_resume_payload()
    second = _normalized_resume_payload()
    assert first == second


def test_no_tex_or_pdf_output_generated() -> None:
    payload = _normalized_resume_payload()
    serialized = json.dumps(payload).lower()
    assert ".tex" not in serialized
    assert ".pdf" not in serialized


def test_wrong_project_count_fixture_is_invalid_for_resume_contract() -> None:
    payload = _load_json("sample_resume_with_wrong_project_count.json")
    with pytest.raises(ValueError):
        ResumeContent.model_validate(payload)
