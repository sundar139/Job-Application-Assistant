from app.core.paths import get_backend_root

LATEX_TEMPLATE_DIR = get_backend_root().parent / "templates" / "latex"


def load_template(name: str) -> str:
    path = LATEX_TEMPLATE_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Template not found: {path}")
    return path.read_text(encoding="utf-8")


def required_placeholders(document_type: str) -> set[str]:
    if document_type == "resume":
        return {
            "FULL_NAME",
            "EMAIL",
            "LINKEDIN_URL",
            "GITHUB_URL",
            "PORTFOLIO_URL",
            "PUBLICATIONS_URL",
            "SUMMARY_SECTION",
            "EXPERIENCE_SECTION",
            "PROJECTS_SECTION",
            "TECHNICAL_SKILLS_SECTION",
            "EDUCATION_SECTION",
        }
    if document_type == "cover_letter":
        return {
            "DATE",
            "FULL_NAME",
            "LOCATION",
            "PHONE",
            "EMAIL",
            "HIRING_MANAGER_NAME",
            "COMPANY_NAME",
            "COMPANY_ADDRESS",
            "OPENING_PARAGRAPH",
            "PROJECT_ALIGNMENT_PARAGRAPH",
            "EXPERIENCE_ALIGNMENT_PARAGRAPH",
            "CLOSING_PARAGRAPH",
        }
    raise ValueError(f"Unsupported template type: {document_type}")
