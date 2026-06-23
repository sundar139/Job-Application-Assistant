from pathlib import Path

import pytest

from app.services.rendering.page_counter import PageCountError, count_pdf_pages


def test_missing_pdf_returns_clean_error(tmp_path: Path) -> None:
    with pytest.raises(PageCountError):
        count_pdf_pages(tmp_path / "missing.pdf")
