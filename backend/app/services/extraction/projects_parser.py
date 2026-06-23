import re

from app.models.project import ProjectExtraction
from app.services.extraction.evidence import build_evidence_item, extract_github_urls


def _extract_section(text: str, section_name: str) -> str:
    pattern = re.compile(
        rf"##\s*{re.escape(section_name)}\s*(.+?)(?=\n##\s+|\Z)",
        re.IGNORECASE | re.DOTALL,
    )
    match = pattern.search(text)
    return match.group(1).strip() if match else ""


def _extract_value(line: str, label: str) -> str | None:
    pattern = re.compile(rf"^\s*{re.escape(label)}\s*:\s*(.+)$", re.IGNORECASE)
    match = pattern.search(line.strip())
    return match.group(1).strip() if match else None


def _extract_metrics_from_lines(lines: list[str]) -> list[str]:
    metrics = []
    for line in lines:
        if any(token in line for token in ["%", "x", "ms", "hours", "users", "k", "K"]):
            if line.strip().startswith("-"):
                metrics.append(line.strip().lstrip("-").strip())
            elif line.strip().startswith("Metric:"):
                metrics.append(line.split(":", 1)[1].strip())
    return metrics


def parse_projects_text(text: str) -> list[ProjectExtraction]:
    if not text.strip():
        raise ValueError("Projects input text is empty")

    section = _extract_section(text, "Projects")
    if not section:
        section = text

    blocks = [block.strip() for block in section.split("\n\n") if block.strip()]
    projects: list[ProjectExtraction] = []

    for block in blocks:
        lines = [line.rstrip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue

        title_line = lines[0]
        if not title_line.startswith("###"):
            continue

        name = title_line.lstrip("#").strip()
        role = None
        tech_stack: list[str] = []
        github_url = None
        domain = None
        dates = None
        source_descriptions: list[str] = []

        for line in lines[1:]:
            extracted_role = _extract_value(line, "Role")
            extracted_stack = _extract_value(line, "Tech Stack")
            extracted_github = _extract_value(line, "GitHub")
            extracted_domain = _extract_value(line, "Domain")
            extracted_dates = _extract_value(line, "Dates")

            if extracted_role is not None:
                role = extracted_role
                continue
            if extracted_stack is not None:
                tech_stack = [part.strip() for part in extracted_stack.split(",") if part.strip()]
                continue
            if extracted_github is not None:
                github_url = extracted_github
                continue
            if extracted_domain is not None:
                domain = extracted_domain
                continue
            if extracted_dates is not None:
                dates = extracted_dates
                continue

            stripped = line.strip()
            if stripped.startswith("-"):
                source_descriptions.append(stripped.lstrip("-").strip())

        if github_url is None:
            github_candidates = extract_github_urls(block)
            github_url = github_candidates[0] if github_candidates else None

        metrics = _extract_metrics_from_lines(lines)
        project = ProjectExtraction(
            name=name,
            role=role,
            tech_stack=tech_stack,
            github_url=github_url,
            domain=domain,
            metrics=metrics,
            dates=dates,
            source_descriptions=source_descriptions,
        )

        evidence = [build_evidence_item(text, "projects.name", name, fallback_line=title_line)]
        if github_url:
            evidence.append(build_evidence_item(text, "projects.github_url", github_url))
        for description in source_descriptions:
            evidence.append(
                build_evidence_item(
                    text,
                    "projects.source_descriptions",
                    description,
                    fallback_line=description,
                )
            )
        project.evidence = evidence

        projects.append(project)

    return projects
