from app.models.experience import ExperienceRoleExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent


def supported_employers(experience: list[ExperienceRoleExtraction]) -> set[str]:
    return {item.company for item in experience}


def supported_titles(experience: list[ExperienceRoleExtraction]) -> set[str]:
    return {item.title for item in experience}


def supported_dates(experience: list[ExperienceRoleExtraction]) -> set[str]:
    return {item.dates for item in experience}


def supported_skills_and_tools(
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
) -> set[str]:
    values: set[str] = set(profile.skills + profile.tools)
    for project in projects:
        values.update(project.tech_stack)
    for role in experience:
        values.update(role.tools)
    return values


def supported_github_links(projects: list[ProjectExtraction]) -> set[str]:
    return {item.github_url for item in projects if item.github_url}


def has_placeholder(value: str) -> bool:
    token = value.lower()
    return any(marker in token for marker in ("tbd", "todo", "placeholder", "unknown"))


def find_placeholder_claims(content: ResumeContent) -> list[str]:
    flagged: list[str] = []
    for role in content.experience:
        for bullet in role.bullets:
            if has_placeholder(bullet):
                flagged.append(bullet)
    for project in content.projects:
        for bullet in project.bullets:
            if has_placeholder(bullet):
                flagged.append(bullet)
    return flagged
