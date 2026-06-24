import json
from pathlib import Path

from app.models.evidence_trace import MAX_EVIDENCE_EXCERPT_CHARS, EvidenceTraceReport
from app.models.resume import ResumeContent
from app.services.validation.evidence_trace_service import (
    build_resume_evidence_traces,
    get_trace_for_field,
)

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _resume_content() -> ResumeContent:
    raw = json.loads((RESUME_FIXTURES / "sample_resume_with_fake_github.json").read_text("utf-8"))
    raw["projects"][0]["github_url"] = "https://github.com/example/claims-triage-copilot"
    return ResumeContent.model_validate(raw)


def test_every_bullet_has_at_least_one_evidence_trace() -> None:
    report = build_resume_evidence_traces(_resume_content(), chat_id="chat-1")
    bullet_traces = [
        trace
        for trace in report.traces
        if trace.artifact_type in ("project_bullet", "experience_bullet")
    ]
    assert bullet_traces
    for trace in bullet_traces:
        assert trace.sources, f"missing evidence for {trace.field_path}"


def test_trace_contains_filename_and_section() -> None:
    report = build_resume_evidence_traces(_resume_content())
    trace = next(t for t in report.traces if t.artifact_type == "project_bullet")
    source = trace.sources[0]
    assert source.source_filename
    assert source.source_section


def test_field_path_lookup_works() -> None:
    report = build_resume_evidence_traces(_resume_content())
    trace = get_trace_for_field(report, "projects[0].bullets[0]")
    assert trace is not None
    assert trace.field_path == "projects[0].bullets[0]"


def test_missing_evidence_produces_warning() -> None:
    content = _resume_content()
    # Strip evidence from the first project so its bullets have no support.
    content.projects[0].evidence_sources = []
    report = build_resume_evidence_traces(content)
    warned = [
        t
        for t in report.traces
        if t.field_path.startswith("projects[0].bullets") and t.warning
    ]
    assert warned
    assert report.warnings


def test_evidence_excerpt_does_not_dump_entire_document() -> None:
    content = _resume_content()
    long_value = "word " * 500
    content.projects[0].evidence_sources[0].source_value = long_value
    report = build_resume_evidence_traces(content)
    for trace in report.traces:
        for source in trace.sources:
            assert len(source.evidence_text) <= MAX_EVIDENCE_EXCERPT_CHARS


def test_report_is_serializable() -> None:
    report = build_resume_evidence_traces(_resume_content())
    assert isinstance(report, EvidenceTraceReport)
    assert report.model_dump(mode="json")["traces"]
