"""Aggregate compact evidence traces for generated artifacts.

Every trace links a piece of generated text (a bullet, paragraph, project, or skill)
to one or more source excerpts. Excerpts are truncated so full source documents are
never exposed. When a generated bullet has no supporting evidence, the trace carries a
clear warning rather than being silently dropped.
"""

import json
import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.models.evidence_trace import (
    MAX_EVIDENCE_EXCERPT_CHARS,
    EvidenceTrace,
    EvidenceTraceReport,
    EvidenceTraceSource,
)

_WORD_RE = re.compile(r"[a-z0-9]+")

_FILENAME_BY_KIND = {
    "projects": "Projects.md",
    "experience": "Experience.md",
    "resume": "Profile.md",
    "profile": "Profile.md",
    "job_description": "JobDescription.md",
    "cover_letter": "CoverLetter",
    "resume_content": "Resume",
}


def _filename_for(source: Any) -> str:
    if getattr(source, "source_filename", None):
        return source.source_filename
    kind = getattr(source, "source_kind", None) or "source"
    return _FILENAME_BY_KIND.get(kind, f"{kind}.md")


def _excerpt(text: str) -> str:
    text = text.strip()
    if len(text) <= MAX_EVIDENCE_EXCERPT_CHARS:
        return text
    return text[: MAX_EVIDENCE_EXCERPT_CHARS - 1].rstrip() + "…"


def _tokens(text: str) -> set[str]:
    return set(_WORD_RE.findall(text.lower()))


def _to_trace_source(evidence: Any) -> EvidenceTraceSource:
    return EvidenceTraceSource(
        source_filename=_filename_for(evidence),
        source_kind=getattr(evidence, "source_kind", None),
        source_section=getattr(evidence, "field_name", None),
        evidence_text=_excerpt(getattr(evidence, "source_value", "") or ""),
        character_start=getattr(evidence, "character_start", None),
        character_end=getattr(evidence, "character_end", None),
    )


def _match_sources(generated_text: str, evidence_sources: list[Any]) -> list[Any]:
    bullet_tokens = _tokens(generated_text)
    scored: list[tuple[int, Any]] = []
    for evidence in evidence_sources:
        overlap = len(bullet_tokens & _tokens(getattr(evidence, "source_value", "") or ""))
        if overlap > 0:
            scored.append((overlap, evidence))
    if scored:
        scored.sort(key=lambda item: item[0], reverse=True)
        return [evidence for _, evidence in scored]
    return list(evidence_sources)


def _build_trace(
    *,
    artifact_type: str,
    field_path: str,
    generated_text: str,
    evidence_sources: list[Any],
    chat_id: str | None,
    artifact_id: str | None,
    risk_level: str | None,
) -> EvidenceTrace:
    matched = _match_sources(generated_text, evidence_sources)
    trace_sources = [_to_trace_source(evidence) for evidence in matched[:3]]
    warning = None
    if not trace_sources:
        warning = "No supporting evidence found for this generated text."
    return EvidenceTrace(
        artifact_id=artifact_id,
        chat_id=chat_id,
        artifact_type=artifact_type,
        field_path=field_path,
        generated_text=generated_text,
        sources=trace_sources,
        risk_level=risk_level,
        warning=warning,
    )


def build_resume_evidence_traces(
    resume_content: Any,
    *,
    chat_id: str | None = None,
    artifact_id: str | None = None,
) -> EvidenceTraceReport:
    traces: list[EvidenceTrace] = []
    warnings: list[str] = []

    for p_index, project in enumerate(getattr(resume_content, "projects", []) or []):
        evidence = list(getattr(project, "evidence_sources", []) or [])
        traces.append(
            _build_trace(
                artifact_type="selected_project",
                field_path=f"projects[{p_index}].name",
                generated_text=project.name,
                evidence_sources=evidence,
                chat_id=chat_id,
                artifact_id=artifact_id,
                risk_level=None,
            )
        )
        for b_index, bullet in enumerate(project.bullets or []):
            trace = _build_trace(
                artifact_type="project_bullet",
                field_path=f"projects[{p_index}].bullets[{b_index}]",
                generated_text=bullet,
                evidence_sources=evidence,
                chat_id=chat_id,
                artifact_id=artifact_id,
                risk_level=None,
            )
            traces.append(trace)
            if trace.warning:
                warnings.append(f"{trace.field_path}: {trace.warning}")

    for e_index, entry in enumerate(getattr(resume_content, "experience", []) or []):
        evidence = list(getattr(entry, "evidence_sources", []) or [])
        for b_index, bullet in enumerate(entry.bullets or []):
            trace = _build_trace(
                artifact_type="experience_bullet",
                field_path=f"experience[{e_index}].bullets[{b_index}]",
                generated_text=bullet,
                evidence_sources=evidence,
                chat_id=chat_id,
                artifact_id=artifact_id,
                risk_level=None,
            )
            traces.append(trace)
            if trace.warning:
                warnings.append(f"{trace.field_path}: {trace.warning}")

    skills = getattr(resume_content, "skills", None)
    if skills is not None:
        support = getattr(skills, "evidence_support", {}) or {}
        for category, evidence_list in support.items():
            if evidence_list:
                traces.append(
                    _build_trace(
                        artifact_type="skill_item",
                        field_path=f"skills.categories.{category}",
                        generated_text=category,
                        evidence_sources=list(evidence_list),
                        chat_id=chat_id,
                        artifact_id=artifact_id,
                        risk_level=None,
                    )
                )

    return EvidenceTraceReport(
        chat_id=chat_id, artifact_id=artifact_id, traces=traces, warnings=warnings
    )


def build_cover_letter_evidence_traces(
    cover_letter_content: Any,
    *,
    chat_id: str | None = None,
) -> EvidenceTraceReport:
    traces: list[EvidenceTrace] = []
    warnings: list[str] = []
    evidence = list(getattr(cover_letter_content, "evidence_sources", []) or [])
    paragraphs = {
        "opening_paragraph": getattr(cover_letter_content, "opening_paragraph", None),
        "project_alignment_paragraph": getattr(
            cover_letter_content, "project_alignment_paragraph", None
        ),
        "experience_alignment_paragraph": getattr(
            cover_letter_content, "experience_alignment_paragraph", None
        ),
        "closing_paragraph": getattr(cover_letter_content, "closing_paragraph", None),
    }
    for field, text in paragraphs.items():
        if not text:
            continue
        trace = _build_trace(
            artifact_type="cover_letter_paragraph",
            field_path=field,
            generated_text=text,
            evidence_sources=evidence,
            chat_id=chat_id,
            artifact_id=None,
            risk_level=None,
        )
        traces.append(trace)
        if trace.warning:
            warnings.append(f"{field}: {trace.warning}")
    return EvidenceTraceReport(chat_id=chat_id, traces=traces, warnings=warnings)


def get_trace_for_field(
    report: EvidenceTraceReport, field_path: str
) -> EvidenceTrace | None:
    for trace in report.traces:
        if trace.field_path == field_path:
            return trace
    return None


def persist_evidence_traces(
    db: Session, chat_id: str | None, traces: list[EvidenceTrace]
) -> None:
    for trace in traces:
        db.add(
            models.EvidenceTraceRecord(
                chat_id=chat_id,
                artifact_id=trace.artifact_id,
                artifact_type=trace.artifact_type,
                field_path=trace.field_path,
                payload_json=json.dumps(trace.model_dump(mode="json"), ensure_ascii=False),
            )
        )
    db.commit()


def list_evidence_traces(
    db: Session,
    *,
    chat_id: str | None = None,
    artifact_id: str | None = None,
) -> list[EvidenceTrace]:
    stmt = select(models.EvidenceTraceRecord).order_by(models.EvidenceTraceRecord.field_path)
    if chat_id is not None:
        stmt = stmt.where(models.EvidenceTraceRecord.chat_id == chat_id)
    if artifact_id is not None:
        stmt = stmt.where(models.EvidenceTraceRecord.artifact_id == artifact_id)
    return [
        EvidenceTrace.model_validate(json.loads(row.payload_json))
        for row in db.scalars(stmt).all()
    ]
