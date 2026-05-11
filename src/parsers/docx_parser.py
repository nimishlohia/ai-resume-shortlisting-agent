"""DOCX resume text extraction using python-docx."""

from __future__ import annotations

import logging
from pathlib import Path

from docx import Document

from src.security.validators import sanitize_text, validate_text


logger = logging.getLogger(__name__)


def extract_text_from_docx(file_path: str | Path) -> str:
    """Extract clean plain text from a DOCX resume."""

    path = Path(file_path)
    try:
        document = Document(path)
        text_parts = [paragraph.text for paragraph in document.paragraphs if paragraph.text]

        extracted_text = sanitize_text("\n".join(text_parts))
        validation = validate_text(extracted_text)
        if not validation.is_valid:
            raise ValueError("; ".join(validation.errors))

        return extracted_text
    except Exception as exc:
        logger.exception("Failed to parse DOCX resume: %s", exc.__class__.__name__)
        raise RuntimeError("Failed to parse DOCX resume.") from exc
