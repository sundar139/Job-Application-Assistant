import re

from app.models.rendering import RenderError

PLACEHOLDER_PATTERN = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def inject_placeholders(template: str, values: dict[str, str]) -> str:
    output = template
    for key, value in values.items():
        output = output.replace(f"{{{{{key}}}}}", value)

    unresolved = sorted(set(PLACEHOLDER_PATTERN.findall(output)))
    if unresolved:
        names = ", ".join(unresolved)
        raise ValueError(f"Unreplaced placeholders detected: {names}")
    return output


def validate_placeholder_inputs(template: str, values: dict[str, str]) -> list[RenderError]:
    expected = {item.strip("{}") for item in PLACEHOLDER_PATTERN.findall(template)}
    provided = set(values.keys())
    missing = sorted(expected - provided)
    if not missing:
        return []

    return [
        RenderError(
            code="missing_placeholder_values",
            message="Missing placeholder values: " + ", ".join(missing),
        )
    ]
