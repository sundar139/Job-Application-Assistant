"""Regression: claim risk detection flags unsupported claims and clears supported ones."""

import json
from pathlib import Path

from app.models.resume import ResumeContent
from app.services.validation.claim_risk_detector import (
    build_source_corpus,
    detect_claim_risk,
    detect_resume_claim_risks,
)

DASHBOARD_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "dashboard"
)
RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_unsupported_metric_claim_is_high_risk() -> None:
    payload = _load(DASHBOARD_FIXTURES / "unsupported_metric_claim.json")
    risk = detect_claim_risk(
        payload["claim_text"],
        sources=payload["sources"],
        artifact_type="resume_bullet",
    )
    assert risk.risk_level == "high"


def test_supported_project_bullet_is_low_risk() -> None:
    payload = _load(DASHBOARD_FIXTURES / "supported_project_bullet.json")
    risk = detect_claim_risk(
        payload["claim_text"],
        sources=payload["sources"],
        artifact_type="project_bullet",
    )
    assert risk.risk_level in ("low", "clean", "medium")
    assert risk.risk_level == "low"


def test_resume_bullets_each_receive_a_risk_assessment() -> None:
    sources_payload = _load(RESUME_FIXTURES / "sample_resume_sources.json")
    from app.models.experience import ExperienceRoleExtraction
    from app.models.profile import ProfileExtraction
    from app.models.project import ProjectExtraction

    profile = ProfileExtraction.model_validate(sources_payload["profile"])
    projects = [ProjectExtraction.model_validate(item) for item in sources_payload["projects"]]
    experience = [
        ExperienceRoleExtraction.model_validate(item) for item in sources_payload["experience"]
    ]
    corpus = build_source_corpus(profile=profile, projects=projects, experience=experience)

    raw = _load(RESUME_FIXTURES / "sample_resume_with_fake_github.json")
    raw["projects"][0]["github_url"] = "https://github.com/example/claims-triage-copilot"
    resume = ResumeContent.model_validate(raw)

    risks = detect_resume_claim_risks(resume, sources=corpus)
    # Every project and experience bullet receives a risk assessment.
    expected = sum(len(p.bullets) for p in resume.projects) + sum(
        len(e.bullets) for e in resume.experience
    )
    assert len(risks) == expected
    assert all(risk.risk_level in ("low", "medium", "high") for risk in risks)
