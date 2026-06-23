import re

from app.models.profile import (
    ProfileContact,
    ProfileEducationEntry,
    ProfileExperienceEntry,
    ProfileExtraction,
)
from app.services.extraction.evidence import (
    build_evidence_item,
    extract_catalog_terms,
    extract_emails_and_links,
    preserve_date_spans,
)

SKILL_CATALOG = [
    "Python",
    "FastAPI",
    "SQLAlchemy",
    "RAG",
    "LangChain",
    "Docker",
    "PostgreSQL",
    "Pandas",
]
TOOL_CATALOG = ["Git", "Docker", "FastAPI", "SQLAlchemy", "Pytest", "Ruff"]
DOMAIN_CATALOG = ["Healthcare", "FinTech", "Enterprise Applications", "EdTech"]


def _extract_name(text: str) -> str | None:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("Name:"):
            return stripped.split(":", 1)[1].strip()
    return None


def _extract_section(text: str, section_name: str) -> str:
    pattern = re.compile(
        rf"##\s*{re.escape(section_name)}\s*(.+?)(?=\n##\s+|\Z)",
        re.IGNORECASE | re.DOTALL,
    )
    match = pattern.search(text)
    return match.group(1).strip() if match else ""


def _parse_education(section_text: str, source_text: str) -> list[ProfileEducationEntry]:
    entries: list[ProfileEducationEntry] = []
    for line in section_text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("-"):
            continue

        body = stripped.lstrip("-").strip()
        parts = [part.strip() for part in body.split("|")]
        degree = parts[0] if parts else body
        institution = parts[1] if len(parts) > 1 else None
        dates = parts[2] if len(parts) > 2 else None
        location = parts[3] if len(parts) > 3 else None

        evidence = [build_evidence_item(source_text, "education", degree, fallback_line=line)]
        entries.append(
            ProfileEducationEntry(
                degree=degree,
                institution=institution,
                dates=dates,
                location=location,
                evidence=evidence,
            )
        )

    return entries


def _parse_experience(section_text: str, source_text: str) -> list[ProfileExperienceEntry]:
    entries: list[ProfileExperienceEntry] = []
    blocks = [block.strip() for block in section_text.split("\n\n") if block.strip()]

    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue

        header = lines[0]
        if "|" not in header:
            continue

        header_parts = [part.strip() for part in header.split("|")]
        title_and_employer = header_parts[0]
        dates = header_parts[1] if len(header_parts) > 1 else ""
        location = header_parts[2] if len(header_parts) > 2 else None

        if " at " not in title_and_employer:
            continue

        title, employer = [part.strip() for part in title_and_employer.split(" at ", 1)]
        bullets = [line.lstrip("-").strip() for line in lines[1:] if line.startswith("-")]

        evidence = [
            build_evidence_item(source_text, "experience_roles", title, fallback_line=header),
            build_evidence_item(source_text, "experience_roles", employer, fallback_line=header),
            build_evidence_item(source_text, "experience_roles", dates, fallback_line=header),
        ]
        entries.append(
            ProfileExperienceEntry(
                title=title,
                employer=employer,
                location=location,
                dates=dates,
                bullets=bullets,
                evidence=evidence,
            )
        )

    return entries


def _parse_list_section(section_text: str) -> list[str]:
    values: list[str] = []
    for line in section_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("-"):
            values.append(stripped.lstrip("-").strip())
    return values


def parse_profile_text(text: str) -> ProfileExtraction:
    if not text.strip():
        raise ValueError("Profile input text is empty")

    name = _extract_name(text)
    emails, links = extract_emails_and_links(text)

    education_section = _extract_section(text, "Education")
    experience_section = _extract_section(text, "Experience")
    certifications_section = _extract_section(text, "Certifications")
    publications_section = _extract_section(text, "Publications")

    education = _parse_education(education_section, text)
    experience_roles = _parse_experience(experience_section, text)
    certifications = _parse_list_section(certifications_section)
    publications = _parse_list_section(publications_section)

    dates = preserve_date_spans(text)

    profile = ProfileExtraction(
        contact=ProfileContact(name=name, email=emails[0] if emails else None),
        education=education,
        experience_roles=experience_roles,
        skills=extract_catalog_terms(text, SKILL_CATALOG),
        certifications=certifications,
        publications=publications,
        links=links,
        metrics=re.findall(r"\b\d+(?:%|\+|x|ms|M|K)?\b", text),
        tools=extract_catalog_terms(text, TOOL_CATALOG),
        domains=extract_catalog_terms(text, DOMAIN_CATALOG),
        dates=dates,
    )

    profile_evidence = []
    for role in profile.experience_roles:
        profile_evidence.extend(role.evidence)
    for edu in profile.education:
        profile_evidence.extend(edu.evidence)
    for link in profile.links:
        profile_evidence.append(build_evidence_item(text, "links", link))

    profile.evidence = profile_evidence
    return profile
