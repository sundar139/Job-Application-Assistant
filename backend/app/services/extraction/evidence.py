import re
from collections.abc import Iterable

from app.models.structured_common import EvidenceItem

BULLET_PREFIX_PATTERN = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+")
GITHUB_URL_PATTERN = re.compile(r"https?://github\.com/[^\s)]+", re.IGNORECASE)
URL_PATTERN = re.compile(r"https?://[^\s)]+", re.IGNORECASE)
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
DATE_SPAN_PATTERN = re.compile(
    r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December)?\s*\d{4}\s*(?:-|to|–|—)\s*(?:Present|Current|Now|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December)?\s*\d{4})",
    re.IGNORECASE,
)


def normalize_whitespace(text: str) -> str:
    normalized_lines = [" ".join(line.strip().split()) for line in text.splitlines()]
    return "\n".join(line for line in normalized_lines if line)


def extract_bullets(text: str) -> list[str]:
    bullets: list[str] = []
    for line in text.splitlines():
        if BULLET_PREFIX_PATTERN.match(line):
            cleaned = BULLET_PREFIX_PATTERN.sub("", line).strip()
            if cleaned:
                bullets.append(cleaned)
    return bullets


def split_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current = "main"
    sections[current] = []

    for line in text.splitlines():
        stripped = line.strip()
        is_markdown_header = stripped.startswith("#")
        is_colon_header = stripped.endswith(":") and len(stripped) <= 120
        if stripped and (is_markdown_header or is_colon_header):
            current = stripped.lstrip("#").rstrip(":").strip().lower().replace(" ", "_")
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)

    return {
        name: "\n".join(lines).strip()
        for name, lines in sections.items()
        if any(line.strip() for line in lines)
    }


def extract_github_urls(text: str) -> list[str]:
    return list(dict.fromkeys(GITHUB_URL_PATTERN.findall(text)))


def extract_emails_and_links(text: str) -> tuple[list[str], list[str]]:
    emails = list(dict.fromkeys(EMAIL_PATTERN.findall(text)))
    links = list(dict.fromkeys(URL_PATTERN.findall(text)))
    return emails, links


def preserve_date_spans(text: str) -> list[str]:
    return [match.group(0).strip() for match in DATE_SPAN_PATTERN.finditer(text)]


def extract_catalog_terms(text: str, catalog: Iterable[str]) -> list[str]:
    found: list[str] = []
    for term in catalog:
        pattern = re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE)
        match = pattern.search(text)
        if match:
            found.append(match.group(0))
    return found


def _line_for_value(text: str, value: str) -> str:
    for line in text.splitlines():
        if value in line:
            return line.strip()
    return value


def build_evidence_item(
    source_text: str,
    field_name: str,
    extracted_value: str,
    *,
    source_document_id: str | None = None,
    source_filename: str | None = None,
    source_kind: str | None = None,
    fallback_line: str | None = None,
) -> EvidenceItem:
    value = extracted_value.strip()
    start = source_text.find(value) if value else -1
    end = start + len(value) if start >= 0 else None

    if start >= 0:
        evidence_text = _line_for_value(source_text, value)
    else:
        evidence_text = (fallback_line or value).strip()
        start = None

    return EvidenceItem(
        source_document_id=source_document_id,
        source_filename=source_filename,
        source_kind=source_kind,
        field_name=field_name,
        extracted_value=value,
        evidence_text=evidence_text,
        character_start=start,
        character_end=end,
    )
