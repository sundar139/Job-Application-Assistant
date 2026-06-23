from pathlib import Path

import fitz


class PageCountError(Exception):
    pass


def count_pdf_pages(pdf_path: str | Path) -> int:
    path = Path(pdf_path)
    if not path.exists():
        raise PageCountError(f"PDF not found: {path}")

    try:
        with fitz.open(path) as document:
            return document.page_count
    except Exception as exc:  # pragma: no cover - defensive branch
        raise PageCountError(f"Unable to read PDF: {path}") from exc
