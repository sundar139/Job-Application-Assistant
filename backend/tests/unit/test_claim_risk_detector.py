import json
from pathlib import Path

from app.services.validation.claim_risk_detector import detect_claim_risk
from app.validators.claim_risk_validation import build_claim_risk_report

DASHBOARD_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "dashboard"
)

SOURCES = [
    "Claims Triage Copilot: built with FastAPI and RAG to triage insurance claims at scale.",
    "FastAPI RAG LangChain Docker",
]


def _risk(claim: str, sources: list[str] | None = None):
    return detect_claim_risk(
        claim,
        sources=sources if sources is not None else SOURCES,
        artifact_type="project_bullet",
    )


def test_unsupported_metric_is_high_risk() -> None:
    payload = json.loads((DASHBOARD_FIXTURES / "unsupported_metric_claim.json").read_text("utf-8"))
    risk = _risk(payload["claim_text"], payload["sources"])
    assert risk.risk_level == "high"
    assert risk.recommended_fix is not None


def test_unsupported_github_link_is_high_risk() -> None:
    risk = _risk("See https://github.com/fake-org/made-up-repo for details.")
    assert risk.risk_level == "high"
    assert "GitHub" in risk.reason


def test_unsupported_proper_noun_is_high_risk() -> None:
    risk = _risk("AWS Certified Solutions Architect at Initech.")
    assert risk.risk_level == "high"


def test_supported_bullet_is_low_risk() -> None:
    payload = json.loads((DASHBOARD_FIXTURES / "supported_project_bullet.json").read_text("utf-8"))
    risk = _risk(payload["claim_text"], payload["sources"])
    assert risk.risk_level == "low"
    assert risk.recommended_fix is None


def test_partially_supported_claim_is_medium_risk() -> None:
    risk = _risk("Built Claims Triage Copilot using FastAPI and RAG reliably.")
    assert risk.risk_level == "medium"
    assert risk.recommended_fix is not None


def test_recommended_fix_present_for_elevated_risk() -> None:
    for claim in (
        "Reduced latency by 99% in production.",
        "Built Claims Triage Copilot using FastAPI and RAG reliably.",
    ):
        risk = _risk(claim)
        assert risk.risk_level in ("medium", "high")
        assert risk.recommended_fix


def test_no_validation_warning_is_hidden() -> None:
    risks = [
        _risk("Reduced latency by 99% in production."),
        _risk("Built Claims Triage Copilot using FastAPI and RAG reliably."),
        _risk("Built Claims Triage Copilot using FastAPI and RAG."),
    ]
    report = build_claim_risk_report(risks)
    elevated = [risk for risk in risks if risk.risk_level in ("medium", "high")]
    assert len(report.warnings) == len(elevated)
    assert report.high_risk_count + report.medium_risk_count == len(elevated)
