import re

from app.models.email import (
    APPLY_ORIENTED_EMAIL_TYPES,
    BODY_MAX_WORDS,
    BODY_MIN_WORDS,
    SUBJECT_MAX_LENGTH,
    EmailContent,
    EmailValidationCheck,
    EmailValidationResult,
    count_words,
)
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.resume import ResumeContent

_PLACEHOLDER_PATTERN = re.compile(r"^\[.+\]$")
_PERCENT_PATTERN = re.compile(r"\d+(?:\.\d+)?%")


def _check(check_id: str, passed: bool, message: str, risk: str = "medium") -> EmailValidationCheck:
    return EmailValidationCheck(
        check_id=check_id,
        status="pass" if passed else "fail",
        risk_level="low" if passed else risk,
        message=message,
    )


def _normalize(value: str | None) -> str:
    return (value or "").strip().lower()


def _supported_percent_tokens(
    *,
    resume_content: ResumeContent,
    extra_sources: list[str],
) -> set[str]:
    tokens: set[str] = set()
    payload = resume_content.model_dump_json()
    tokens.update(match.lower() for match in _PERCENT_PATTERN.findall(payload))
    for value in extra_sources:
        tokens.update(match.lower() for match in _PERCENT_PATTERN.findall(value))
    return tokens


def validate_email_against_sources(
    email: EmailContent,
    *,
    job_description: JDExtraction,
    resume_content: ResumeContent,
    fit_report: FitReport,
    supported_metrics: list[str] | None = None,
) -> EmailValidationResult:
    checks: list[EmailValidationCheck] = []
    warnings: list[str] = []

    # Subject length
    checks.append(
        _check(
            "subject_length",
            len(email.subject) <= SUBJECT_MAX_LENGTH,
            f"Subject must be {SUBJECT_MAX_LENGTH} characters or fewer.",
            risk="high",
        )
    )

    # Body word count
    word_count = count_words(email.body)
    checks.append(
        _check(
            "body_word_count",
            BODY_MIN_WORDS <= word_count <= BODY_MAX_WORDS,
            f"Body must contain between {BODY_MIN_WORDS} and {BODY_MAX_WORDS} words.",
            risk="high",
        )
    )

    # Greeting present
    checks.append(
        _check(
            "greeting_present",
            bool(email.greeting.strip()),
            "A greeting must be present.",
        )
    )

    # Professional closing present
    checks.append(
        _check(
            "closing_present",
            bool(email.closing.strip()),
            "A professional closing must be present.",
        )
    )

    # Placeholder bracket format
    placeholders_ok = all(
        _PLACEHOLDER_PATTERN.match(item.strip()) for item in email.placeholders
    )
    checks.append(
        _check(
            "placeholder_bracket_format",
            placeholders_ok,
            "Placeholder fields must use bracket format, e.g. [Recruiter Name].",
        )
    )

    # No project outside the resume selected projects
    selected = {item.name.strip().lower() for item in resume_content.projects}
    haystack = f"{email.subject}\n{email.body}".lower()
    referenced_outside: list[str] = []
    for declared in email.selected_project_names:
        if declared.strip().lower() not in selected:
            referenced_outside.append(declared)
    no_outside_project = not referenced_outside
    checks.append(
        _check(
            "no_non_selected_project",
            no_outside_project,
            "Emails must not reference projects outside the resume selected projects.",
            risk="high",
        )
    )
    if not no_outside_project:
        warnings.append(
            "Email references projects outside the selected resume projects: "
            + ", ".join(referenced_outside)
        )

    # Company name matches source
    jd_company = _normalize(job_description.company_name)
    company_ok = bool(jd_company) and _normalize(email.company_name) == jd_company
    checks.append(
        _check(
            "company_matches_source",
            company_ok,
            "Company name must match the job description.",
            risk="high",
        )
    )
    if company_ok:
        checks.append(
            _check(
                "company_present_in_body",
                jd_company in haystack,
                "Company name should appear in the email.",
                risk="low",
            )
        )

    # Job title matches source
    jd_title = _normalize(job_description.job_title)
    title_ok = bool(jd_title) and _normalize(email.job_title) == jd_title
    checks.append(
        _check(
            "job_title_matches_source",
            title_ok,
            "Job title must match the job description.",
            risk="high",
        )
    )

    # No unsupported numeric claims
    supported_tokens = _supported_percent_tokens(
        resume_content=resume_content,
        extra_sources=supported_metrics or [],
    )
    used_tokens = {match.lower() for match in _PERCENT_PATTERN.findall(email.body)}
    unsupported = sorted(used_tokens - supported_tokens)
    checks.append(
        _check(
            "no_unsupported_claims",
            not unsupported,
            "Emails must not include unsupported numeric claims.",
            risk="high",
        )
    )
    if unsupported:
        warnings.append("Unsupported numeric claims: " + ", ".join(unsupported))

    # Low-fit must not produce apply-oriented emails
    low_fit = fit_report.overall_score < 60.0
    apply_oriented = email.email_type in APPLY_ORIENTED_EMAIL_TYPES
    low_fit_ok = not (low_fit and apply_oriented)
    checks.append(
        _check(
            "low_fit_no_apply_email",
            low_fit_ok,
            "Low-fit roles must not produce apply-oriented submission emails.",
            risk="high",
        )
    )
    if not low_fit_ok:
        warnings.append(
            "Low-fit role cannot generate apply-oriented email of type "
            + email.email_type
        )

    is_valid = all(item.status != "fail" for item in checks)
    return EmailValidationResult(is_valid=is_valid, checks=checks, warnings=warnings)
