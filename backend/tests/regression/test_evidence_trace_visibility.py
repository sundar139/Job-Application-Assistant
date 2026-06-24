"""Regression: every generated résumé bullet exposes a visible evidence source."""

import json
from pathlib import Path

from app.models.evidence_trace import MAX_EVIDENCE_EXCERPT_CHARS
from app.models.resume import ResumeContent
from app.services.validation.evidence_trace_service import build_resume_evidence_traces

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _resume_content() -> ResumeContent:
    raw = json.loads((RESUME_FIXTURES / "sample_resume_with_fake_github.json").read_text("utf-8"))
    raw["projects"][0]["github_url"] = "https://github.com/example/claims-triage-copilot"
    return ResumeContent.model_validate(raw)


def test_every_resume_bullet_shows_evidence_source() -> None:
    report = build_resume_evidence_traces(_resume_content(), chat_id="chat-1")
    bullet_traces = [
        trace
        for trace in report.traces
        if trace.artifact_type in ("project_bullet", "experience_bullet")
    ]
    assert bullet_traces
    for trace in bullet_traces:
        assert trace.sources
        assert trace.sources[0].source_filename
        assert trace.sources[0].source_section


def test_evidence_excerpts_stay_compact() -> None:
    report = build_resume_evidence_traces(_resume_content())
    for trace in report.traces:
        for source in trace.sources:
            assert len(source.evidence_text) <= MAX_EVIDENCE_EXCERPT_CHARS
