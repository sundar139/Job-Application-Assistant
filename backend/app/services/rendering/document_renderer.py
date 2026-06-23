from app.models.cover_letter import CoverLetterContent
from app.models.rendering import (
    LatexCompileResult,
    RenderedArtifact,
    RenderError,
    RenderResult,
    RenderWarning,
)
from app.models.resume import ResumeContent
from app.services.rendering.artifact_storage import build_artifact_directory, new_artifact_id
from app.services.rendering.latex_compiler import compile_tex_to_pdf
from app.services.rendering.latex_escape import escape_latex_text
from app.services.rendering.one_page_enforcer import (
    compact_cover_letter_for_one_page,
    compact_resume_content_for_one_page,
)
from app.services.rendering.page_counter import PageCountError, count_pdf_pages
from app.services.rendering.placeholder_injector import (
    inject_placeholders,
    validate_placeholder_inputs,
)
from app.services.rendering.template_loader import load_template


def _resume_sections(content: ResumeContent) -> dict[str, str]:
    experience_lines = []
    for role in content.experience:
        bullets = " ".join(f"\\\\item {escape_latex_text(item)}" for item in role.bullets)
        experience_lines.append(
            "\\\\textbf{"
            + escape_latex_text(role.title)
            + "}"
            + " at "
            + escape_latex_text(role.company)
            + " ("
            + escape_latex_text(role.dates)
            + ")\\\\\\n"
            + "\\\\begin{itemize}"
            + bullets
            + "\\\\end{itemize}"
        )

    project_lines = []
    for project in content.projects:
        bullets = " ".join(f"\\\\item {escape_latex_text(item)}" for item in project.bullets)
        project_lines.append(
            "\\\\textbf{"
            + escape_latex_text(project.name)
            + "}\\\\\\n"
            + "\\\\begin{itemize}"
            + bullets
            + "\\\\end{itemize}"
        )

    skill_lines = []
    for category, values in content.skills.categories.items():
        if values:
            skill_lines.append(
                "\\\\textbf{"
                + escape_latex_text(category)
                + "}: "
                + escape_latex_text(", ".join(values))
            )

    education_lines = []
    for item in content.education:
        education_lines.append(
            escape_latex_text(item.degree)
            + " - "
            + escape_latex_text(item.institution)
            + " ("
            + escape_latex_text(item.dates)
            + ")"
        )

    return {
        "SUMMARY_SECTION": "",
        "EXPERIENCE_SECTION": "\\\\n".join(experience_lines),
        "PROJECTS_SECTION": "\\\\n".join(project_lines),
        "TECHNICAL_SKILLS_SECTION": "\\\\n".join(skill_lines),
        "EDUCATION_SECTION": "\\\\n".join(education_lines),
    }


def _cover_letter_sections(content: CoverLetterContent) -> dict[str, str]:
    return {
        "DATE": escape_latex_text(content.date),
        "HIRING_MANAGER_NAME": escape_latex_text(
            content.recipient.hiring_manager_name or "Hiring Manager"
        ),
        "COMPANY_NAME": escape_latex_text(content.recipient.company_name),
        "COMPANY_ADDRESS": escape_latex_text(content.recipient.company_address or ""),
        "OPENING_PARAGRAPH": escape_latex_text(content.opening_paragraph),
        "PROJECT_ALIGNMENT_PARAGRAPH": escape_latex_text(content.project_alignment_paragraph),
        "EXPERIENCE_ALIGNMENT_PARAGRAPH": escape_latex_text(content.experience_alignment_paragraph),
        "CLOSING_PARAGRAPH": escape_latex_text(content.closing_paragraph),
    }


def _common_header_values(
    *,
    full_name: str,
    email: str,
    location: str = "",
    phone: str = "",
) -> dict[str, str]:
    return {
        "FULL_NAME": escape_latex_text(full_name),
        "EMAIL": escape_latex_text(email),
        "LINKEDIN_URL": "",
        "GITHUB_URL": "",
        "PORTFOLIO_URL": "",
        "PUBLICATIONS_URL": "",
        "LOCATION": escape_latex_text(location),
        "PHONE": escape_latex_text(phone),
    }


def _render_with_template(
    template_name: str,
    values: dict[str, str],
) -> tuple[str, list[RenderError]]:
    template = load_template(template_name)
    errors = validate_placeholder_inputs(template, values)
    if errors:
        return "", errors

    try:
        rendered = inject_placeholders(template, values)
    except ValueError as exc:
        return "", [RenderError(code="unreplaced_placeholders", message=str(exc))]
    return rendered, []


def render_resume_document(resume_content: ResumeContent, *, chat_id: str) -> RenderResult:
    artifact_id = new_artifact_id()
    output_dir = build_artifact_directory(chat_id, artifact_id)

    values = _common_header_values(
        full_name=resume_content.header.full_name,
        email=resume_content.header.email,
    )
    values.update(_resume_sections(resume_content))

    tex, errors = _render_with_template("resume_template.placeholder.tex", values)
    if errors:
        compile_result = LatexCompileResult(success=False, errors=errors)
        artifact = RenderedArtifact(
            artifact_id=artifact_id,
            artifact_type="resume",
            chat_id=chat_id,
            tex_path=str(output_dir / "resume.tex"),
            compile_success=False,
            validation_status="invalid",
            errors=errors,
        )
        return RenderResult(artifact=artifact, compile_result=compile_result)

    compile_result = compile_tex_to_pdf(tex, output_dir=output_dir, filename_stem="resume")
    warnings: list[RenderWarning] = list(compile_result.warnings)

    page_count: int | None = None
    if compile_result.pdf_path:
        try:
            page_count = count_pdf_pages(compile_result.pdf_path)
        except PageCountError as exc:
            compile_result.errors.append(RenderError(code="page_count_error", message=str(exc)))

    if page_count and page_count > 1:
        compacted, compact_warnings = compact_resume_content_for_one_page(resume_content)
        warnings.extend(
            RenderWarning(code="one_page_compaction", message=item)
            for item in compact_warnings
        )
        values.update(_resume_sections(compacted))
        tex, _ = _render_with_template("resume_template.placeholder.tex", values)
        compile_result = compile_tex_to_pdf(
            tex,
            output_dir=output_dir,
            filename_stem="resume_compacted",
        )
        if compile_result.pdf_path:
            try:
                page_count = count_pdf_pages(compile_result.pdf_path)
            except PageCountError:
                page_count = None

    artifact = RenderedArtifact(
        artifact_id=artifact_id,
        artifact_type="resume",
        chat_id=chat_id,
        tex_path=compile_result.tex_path or str(output_dir / "resume.tex"),
        pdf_path=compile_result.pdf_path,
        log_path=compile_result.log_path,
        page_count=page_count,
        compile_success=compile_result.success,
        validation_status="valid" if compile_result.success else "warning",
        warnings=warnings,
        errors=compile_result.errors,
    )
    return RenderResult(artifact=artifact, compile_result=compile_result)


def render_cover_letter_document(content: CoverLetterContent, *, chat_id: str) -> RenderResult:
    artifact_id = new_artifact_id()
    output_dir = build_artifact_directory(chat_id, artifact_id)

    values = _common_header_values(full_name="Candidate", email="candidate@example.com")
    values.update(_cover_letter_sections(content))

    tex, errors = _render_with_template("cover_letter_template.placeholder.tex", values)
    if errors:
        compile_result = LatexCompileResult(success=False, errors=errors)
        artifact = RenderedArtifact(
            artifact_id=artifact_id,
            artifact_type="cover_letter",
            chat_id=chat_id,
            tex_path=str(output_dir / "cover_letter.tex"),
            compile_success=False,
            validation_status="invalid",
            errors=errors,
        )
        return RenderResult(artifact=artifact, compile_result=compile_result)

    compile_result = compile_tex_to_pdf(tex, output_dir=output_dir, filename_stem="cover_letter")
    warnings: list[RenderWarning] = list(compile_result.warnings)

    page_count: int | None = None
    if compile_result.pdf_path:
        try:
            page_count = count_pdf_pages(compile_result.pdf_path)
        except PageCountError as exc:
            compile_result.errors.append(RenderError(code="page_count_error", message=str(exc)))

    if page_count and page_count > 1:
        compacted, compact_warnings = compact_cover_letter_for_one_page(content)
        warnings.extend(
            RenderWarning(code="one_page_compaction", message=item)
            for item in compact_warnings
        )
        values.update(_cover_letter_sections(compacted))
        tex, _ = _render_with_template("cover_letter_template.placeholder.tex", values)
        compile_result = compile_tex_to_pdf(
            tex,
            output_dir=output_dir,
            filename_stem="cover_letter_compacted",
        )
        if compile_result.pdf_path:
            try:
                page_count = count_pdf_pages(compile_result.pdf_path)
            except PageCountError:
                page_count = None

    artifact = RenderedArtifact(
        artifact_id=artifact_id,
        artifact_type="cover_letter",
        chat_id=chat_id,
        tex_path=compile_result.tex_path or str(output_dir / "cover_letter.tex"),
        pdf_path=compile_result.pdf_path,
        log_path=compile_result.log_path,
        page_count=page_count,
        compile_success=compile_result.success,
        validation_status="valid" if compile_result.success else "warning",
        warnings=warnings,
        errors=compile_result.errors,
    )
    return RenderResult(artifact=artifact, compile_result=compile_result)
