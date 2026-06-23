import re
from pathlib import Path

import fitz
from docx import Document as DocxDocument


class TextExtractionError(Exception):
    pass


class UnsupportedDocumentTypeError(TextExtractionError):
    pass


def normalize_text(text: str) -> str:
    compact = re.sub(r"[ \t]+", " ", text)
    compact = re.sub(r"\n{3,}", "\n\n", compact)
    return compact.strip()


def extract_text(path: str | Path) -> str:
    file_path = Path(path)
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        text_parts: list[str] = []
        with fitz.open(file_path) as pdf:
            for page in pdf:
                text_parts.append(page.get_text("text"))
        return normalize_text("\n".join(text_parts))

    if suffix == ".docx":
        doc = DocxDocument(file_path)
        text = "\n".join(p.text for p in doc.paragraphs)
        return normalize_text(text)

    if suffix in {".md", ".markdown", ".txt"}:
        return normalize_text(file_path.read_text(encoding="utf-8"))

    raise UnsupportedDocumentTypeError(f"Unsupported file type: {suffix or 'no extension'}")
