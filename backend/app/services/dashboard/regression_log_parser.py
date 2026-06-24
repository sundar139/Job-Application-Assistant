"""Parse ``docs/regression_log.md`` into structured entries for the dashboard."""

import re
from pathlib import Path

from app.core.paths import get_backend_root
from app.models.dashboard import RegressionLogEntry, RegressionLogSummary

_FIELD_RE = re.compile(
    r"^\s*-\s*(Mistake|Root cause|Fix|Regression|Lesson|Prevention)\s*:\s*(.*)$",
    re.IGNORECASE,
)

_FIELD_KEY = {
    "mistake": "mistake",
    "root cause": "root_cause",
    "fix": "fix",
    "regression": "regression",
    "lesson": "lesson",
    "prevention": "prevention",
}

_REQUIRED_FIELDS = ("mistake", "root_cause", "fix", "regression", "lesson", "prevention")


def get_regression_log_path() -> Path:
    return get_backend_root().parent / "docs" / "regression_log.md"


def _finalize(entry: dict[str, list[str]]) -> RegressionLogEntry:
    values = {key: " ".join(parts).strip() or None for key, parts in entry.items()}
    is_complete = all(values.get(field) for field in _REQUIRED_FIELDS)
    title = None
    if values.get("mistake"):
        mistake = values["mistake"]
        title = mistake[:80] + ("…" if len(mistake) > 80 else "")
    return RegressionLogEntry(
        title=title,
        mistake=values.get("mistake"),
        root_cause=values.get("root_cause"),
        fix=values.get("fix"),
        regression=values.get("regression"),
        lesson=values.get("lesson"),
        prevention=values.get("prevention"),
        is_complete=is_complete,
    )


def parse_regression_log_text(text: str) -> RegressionLogSummary:
    entries: list[RegressionLogEntry] = []
    current: dict[str, list[str]] | None = None
    current_field: str | None = None

    def new_entry() -> dict[str, list[str]]:
        return {key: [] for key in _REQUIRED_FIELDS}

    for raw_line in text.splitlines():
        match = _FIELD_RE.match(raw_line)
        if match:
            label = match.group(1).strip().lower()
            field = _FIELD_KEY[label]
            inline = match.group(2).strip()
            if field == "mistake":
                if current is not None and any(any(v) for v in current.values()):
                    entries.append(_finalize(current))
                current = new_entry()
            if current is None:
                current = new_entry()
            current_field = field
            if inline:
                current[field].append(inline)
            continue

        stripped = raw_line.strip()
        if stripped and current is not None and current_field is not None:
            current[current_field].append(stripped)

    if current is not None and any(any(v) for v in current.values()):
        entries.append(_finalize(current))

    warnings: list[str] = []
    complete = sum(1 for entry in entries if entry.is_complete)
    if not entries:
        warnings.append("No regression log entries were found.")
    elif complete == 0:
        warnings.append("No complete regression log entries were found.")

    return RegressionLogSummary(
        total_entries=len(entries),
        complete_entries=complete,
        entries=entries,
        warnings=warnings,
    )


def parse_regression_log(path: Path | None = None) -> RegressionLogSummary:
    log_path = path or get_regression_log_path()
    if not log_path.exists():
        return RegressionLogSummary(
            total_entries=0,
            complete_entries=0,
            entries=[],
            warnings=["Regression log file not found."],
        )
    return parse_regression_log_text(log_path.read_text(encoding="utf-8"))
