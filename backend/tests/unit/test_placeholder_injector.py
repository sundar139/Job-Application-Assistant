from app.services.rendering.placeholder_injector import (
    inject_placeholders,
    validate_placeholder_inputs,
)


def test_missing_placeholder_returns_validation_error() -> None:
    template = "Hello {{NAME}} from {{CITY}}"
    errors = validate_placeholder_inputs(template, {"NAME": "Alex"})
    assert errors
    assert errors[0].code == "missing_placeholder_values"


def test_unreplaced_placeholder_returns_validation_error() -> None:
    template = "Hello {{NAME}} from {{CITY}}"
    try:
        inject_placeholders(template, {"NAME": "Alex"})
    except ValueError as exc:
        assert "Unreplaced placeholders" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("Expected ValueError for unresolved placeholders")


def test_injecting_resume_template_has_no_unresolved_placeholders() -> None:
    template = "{{FULL_NAME}} {{EMAIL}} {{SUMMARY_SECTION}}"
    rendered = inject_placeholders(
        template,
        {
            "FULL_NAME": "Alex Rivera",
            "EMAIL": "alex.rivera@example.com",
            "SUMMARY_SECTION": "Summary",
        },
    )
    assert "{{" not in rendered


def test_injecting_cover_letter_template_has_no_unresolved_placeholders() -> None:
    template = "{{DATE}} {{COMPANY_NAME}} {{OPENING_PARAGRAPH}}"
    rendered = inject_placeholders(
        template,
        {
            "DATE": "2026-06-23",
            "COMPANY_NAME": "Pond & Company",
            "OPENING_PARAGRAPH": "Opening",
        },
    )
    assert "{{" not in rendered
