import re

from app.models.experience import ExperienceRoleExtraction
from app.services.extraction.evidence import build_evidence_item, extract_catalog_terms

TOOL_CATALOG = ["Python", "FastAPI", "SQLAlchemy", "Docker", "Pandas", "Airflow"]


def _extract_section(text: str, section_name: str) -> str:
    pattern = re.compile(
        rf"##\s*{re.escape(section_name)}\s*(.+?)(?=\n##\s+|\Z)",
        re.IGNORECASE | re.DOTALL,
    )
    match = pattern.search(text)
    return match.group(1).strip() if match else ""


def parse_experience_text(text: str) -> list[ExperienceRoleExtraction]:
    if not text.strip():
        raise ValueError("Experience input text is empty")

    section = _extract_section(text, "Experience")
    if not section:
        section = text

    blocks = [block.strip() for block in section.split("\n\n") if block.strip()]
    roles: list[ExperienceRoleExtraction] = []

    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue

        header = lines[0]
        if "|" not in header or " at " not in header:
            continue

        parts = [part.strip() for part in header.split("|")]
        title_company = parts[0]
        dates = parts[1] if len(parts) > 1 else ""
        location = parts[2] if len(parts) > 2 else None

        title, company = [part.strip() for part in title_company.split(" at ", 1)]
        bullets = [line.lstrip("-").strip() for line in lines[1:] if line.startswith("-")]

        joined_block = "\n".join(lines)
        tools = extract_catalog_terms(joined_block, TOOL_CATALOG)
        metrics = [
            bullet
            for bullet in bullets
            if any(token in bullet for token in ["%", "x", "ms", "hours", "users", "+"])
        ]

        evidence = [
            build_evidence_item(text, "experience.title", title, fallback_line=header),
            build_evidence_item(text, "experience.company", company, fallback_line=header),
            build_evidence_item(text, "experience.dates", dates, fallback_line=header),
        ]
        for bullet in bullets:
            evidence.append(
                build_evidence_item(text, "experience.bullets", bullet, fallback_line=bullet)
            )

        roles.append(
            ExperienceRoleExtraction(
                title=title,
                company=company,
                location=location,
                dates=dates,
                bullets=bullets,
                tools=tools,
                metrics=metrics,
                evidence=evidence,
            )
        )

    return roles
