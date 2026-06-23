from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.services.scoring.requirement_matcher import match_required_items


def _collect_candidates(
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
) -> list[tuple[str, str, str]]:
    candidates: list[tuple[str, str, str]] = []

    for skill in profile.skills:
        candidates.append((skill, "profile", "profile.skills"))
    for tool in profile.tools:
        candidates.append((tool, "profile", "profile.tools"))

    for project in projects:
        for tech in project.tech_stack:
            candidates.append((tech, "projects", f"project.tech_stack:{project.name}"))
        for bullet in project.source_descriptions:
            candidates.append((bullet, "projects", f"project.source_descriptions:{project.name}"))

    for role in experience:
        for tool in role.tools:
            candidates.append((tool, "experience", f"experience.tools:{role.company}"))
        for bullet in role.bullets:
            candidates.append((bullet, "experience", f"experience.bullets:{role.company}"))

    return candidates


def match_jd_skills_and_tools(
    jd: JDExtraction,
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
) -> dict[str, object]:
    candidates = _collect_candidates(profile, projects, experience)

    required_targets = list(dict.fromkeys(jd.required_skills + jd.required_tools))
    preferred_targets = list(dict.fromkeys(jd.preferred_skills + jd.preferred_tools))

    required_matched, required_missing = match_required_items(required_targets, candidates)
    preferred_matched, preferred_missing = match_required_items(preferred_targets, candidates)

    return {
        "required_matched": required_matched,
        "required_missing": required_missing,
        "preferred_matched": preferred_matched,
        "preferred_missing": preferred_missing,
        "candidate_count": len(candidates),
    }
