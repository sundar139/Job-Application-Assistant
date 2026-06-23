from app.models.cover_letter import CoverLetterContent
from app.models.resume import ResumeContent


def compact_resume_content_for_one_page(content: ResumeContent) -> tuple[ResumeContent, list[str]]:
    candidate = content.model_copy(deep=True)
    warnings: list[str] = []

    for project in candidate.projects:
        if len(project.bullets) > 1:
            project.bullets = project.bullets[:1]
    warnings.append("Compacted project bullets for one-page enforcement.")

    for role in candidate.experience:
        required = 2
        if role.title.strip().lower() == "research assistant":
            required = 2
        role.bullets = role.bullets[:required]
    warnings.append("Compacted experience bullets for one-page enforcement.")

    for project in candidate.projects:
        project.tech_stack = project.tech_stack[:3]
    warnings.append("Compacted project tech stacks for one-page enforcement.")

    if "Summary" in candidate.skills.categories:
        candidate.skills.categories.pop("Summary")
        warnings.append("Removed optional summary section for one-page enforcement.")

    return candidate, warnings


def compact_cover_letter_for_one_page(
    content: CoverLetterContent,
) -> tuple[CoverLetterContent, list[str]]:
    candidate = content.model_copy(deep=True)
    warnings: list[str] = []

    candidate.project_alignment_paragraph = (
        candidate.project_alignment_paragraph[:260].rstrip() + "."
    )
    warnings.append("Reduced cover letter project paragraph length for one-page enforcement.")

    candidate.experience_alignment_paragraph = (
        candidate.experience_alignment_paragraph[:260].rstrip() + "."
    )
    warnings.append("Reduced cover letter experience paragraph length for one-page enforcement.")

    candidate.closing_paragraph = candidate.closing_paragraph[:180].rstrip() + "."
    warnings.append("Compacted closing paragraph for one-page enforcement.")

    return candidate, warnings
