from app.models.extraction import ExtractionInput


class StructuredValidationError(ValueError):
    pass


def validate_extraction_input(payload: ExtractionInput) -> None:
    has_text = bool((payload.text or "").strip())
    has_document_id = bool(payload.document_id)
    if not has_text and not has_document_id:
        raise StructuredValidationError("Either text or document_id must be provided")
