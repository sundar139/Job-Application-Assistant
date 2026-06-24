"""Detect claim risk for generated text against supporting source evidence.

Risk levels:
- ``low``: the claim is directly supported by the source evidence.
- ``medium``: the claim is partially supported or worded more broadly than evidence.
- ``high``: the claim contains an unsupported metric, date, figure, GitHub link, or
  proper noun (employer, title, certification, tool, project, company, etc.).
"""

import re
from typing import Any

from app.models.claim_risk import ClaimRisk
from app.models.resume import ResumeEvidenceSource

_WORD_RE = re.compile(r"[a-zA-Z0-9]+")
_PERCENT_RE = re.compile(r"\d+(?:\.\d+)?%")
_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
_BIGNUM_RE = re.compile(r"\b\d{3,}\b")
_GITHUB_RE = re.compile(r"github\.com/[^\s)]+", re.IGNORECASE)
_CAP_RE = re.compile(r"\b([A-Z][a-zA-Z0-9+.#]{1,})\b")

# Common words plus résumé verbs that should not be treated as proper nouns or
# as meaningful coverage signal.
STOPWORDS = {
    "a", "an", "the", "and", "or", "to", "of", "in", "on", "for", "with", "across",
    "by", "at", "as", "from", "into", "that", "this", "these", "those", "is", "are",
    "was", "were", "be", "been", "i", "we", "my", "our", "it", "its", "their",
    "built", "build", "led", "designed", "developed", "created", "implemented",
    "delivered", "managed", "engineered", "improved", "reduced", "increased",
    "using", "used", "to", "system", "systems", "data", "team", "project",
    "projects", "experience", "role", "work", "worked", "company", "applied",
    "production", "services", "service", "workflows", "workflow", "pipeline",
    "pipelines", "application", "applications",
}

RECOMMENDED_FIX = "Revise to match supported evidence or remove unsupported details."


def build_source_corpus(
    *,
    profile: Any | None = None,
    projects: list[Any] | None = None,
    experience: list[Any] | None = None,
    extra: list[str] | None = None,
) -> list[str]:
    corpus: list[str] = []
    if profile is not None:
        for role in getattr(profile, "experience_roles", []) or []:
            corpus.append(f"{role.title} {role.employer}")
            corpus.extend(role.bullets or [])
        for project in getattr(profile, "projects", []) or []:
            corpus.append(project.name)
            corpus.extend(project.bullets or [])
        corpus.extend(getattr(profile, "skills", []) or [])
        corpus.extend(getattr(profile, "metrics", []) or [])
        corpus.extend(getattr(profile, "tools", []) or [])
        for edu in getattr(profile, "education", []) or []:
            corpus.append(f"{edu.degree} {edu.institution or ''}")
    for project in projects or []:
        corpus.append(project.name)
        corpus.extend(project.tech_stack or [])
        corpus.extend(project.metrics or [])
        corpus.extend(project.source_descriptions or [])
        if project.github_url:
            corpus.append(project.github_url)
    for role in experience or []:
        corpus.append(f"{role.title} {role.company}")
        corpus.extend(role.bullets or [])
        corpus.extend(role.tools or [])
        corpus.extend(role.metrics or [])
    corpus.extend(extra or [])
    return [item for item in corpus if item and item.strip()]


def detect_claim_risk(
    claim_text: str,
    *,
    sources: list[str],
    artifact_type: str,
    source_field: str | None = None,
    chat_id: str | None = None,
    evidence_sources: list[ResumeEvidenceSource] | None = None,
) -> ClaimRisk:
    corpus_text = " \n ".join(sources).lower()
    corpus_words = set(_WORD_RE.findall(corpus_text))

    reasons: list[str] = []
    high = False

    for token in _PERCENT_RE.findall(claim_text):
        if token.lower() not in corpus_text:
            high = True
            reasons.append(f"Unsupported metric '{token}'")
    for token in _YEAR_RE.findall(claim_text):
        if token not in corpus_text:
            high = True
            reasons.append(f"Unsupported date '{token}'")
    for token in _BIGNUM_RE.findall(claim_text):
        if token not in corpus_text:
            high = True
            reasons.append(f"Unsupported figure '{token}'")
    for url in _GITHUB_RE.findall(claim_text):
        normalized = url.lower().rstrip("/.")
        if normalized not in corpus_text:
            high = True
            reasons.append(f"Unsupported GitHub link '{url}'")

    unsupported_caps = sorted(
        {
            token
            for token in _CAP_RE.findall(claim_text)
            if token.lower() not in corpus_words and token.lower() not in STOPWORDS
        }
    )
    if unsupported_caps:
        high = True
        reasons.append("Unsupported proper noun(s): " + ", ".join(unsupported_caps))

    content = [
        word
        for word in _WORD_RE.findall(claim_text.lower())
        if word not in STOPWORDS and not word.isdigit()
    ]
    if content:
        supported = sum(1 for word in content if word in corpus_words)
        coverage = supported / len(content)
    else:
        coverage = 1.0

    if high:
        level = "high"
    elif coverage >= 0.999:
        level = "low"
    elif coverage >= 0.6:
        level = "medium"
        reasons.append("Wording is broader than the supporting evidence.")
    else:
        level = "high"
        reasons.append("Most of the claim is not supported by evidence.")

    reason = "; ".join(reasons) if reasons else "Claim is directly supported by evidence."
    recommended_fix = RECOMMENDED_FIX if level in ("medium", "high") else None

    return ClaimRisk(
        claim_text=claim_text,
        risk_level=level,
        reason=reason,
        recommended_fix=recommended_fix,
        evidence_sources=evidence_sources or [],
        source_field=source_field,
        artifact_type=artifact_type,
        chat_id=chat_id,
    )


def detect_resume_claim_risks(
    resume_content: Any,
    *,
    sources: list[str],
    chat_id: str | None = None,
) -> list[ClaimRisk]:
    risks: list[ClaimRisk] = []
    for p_index, project in enumerate(getattr(resume_content, "projects", []) or []):
        for b_index, bullet in enumerate(project.bullets or []):
            risks.append(
                detect_claim_risk(
                    bullet,
                    sources=sources,
                    artifact_type="project_bullet",
                    source_field=f"projects[{p_index}].bullets[{b_index}]",
                    chat_id=chat_id,
                )
            )
    for e_index, entry in enumerate(getattr(resume_content, "experience", []) or []):
        for b_index, bullet in enumerate(entry.bullets or []):
            risks.append(
                detect_claim_risk(
                    bullet,
                    sources=sources,
                    artifact_type="experience_bullet",
                    source_field=f"experience[{e_index}].bullets[{b_index}]",
                    chat_id=chat_id,
                )
            )
    return risks


def detect_cover_letter_claim_risks(
    cover_letter_content: Any,
    *,
    sources: list[str],
    chat_id: str | None = None,
) -> list[ClaimRisk]:
    risks: list[ClaimRisk] = []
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
        if text:
            risks.append(
                detect_claim_risk(
                    text,
                    sources=sources,
                    artifact_type="cover_letter_paragraph",
                    source_field=field,
                    chat_id=chat_id,
                )
            )
    return risks
