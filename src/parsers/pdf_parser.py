"""PDF resume text extraction using PyMuPDF."""

from __future__ import annotations

import logging
from pathlib import Path

import fitz

from src.security.validators import sanitize_text, validate_text


logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_path: str | Path) -> str:
    """Extract clean plain text from a PDF resume."""

    path = Path(file_path)
    try:
        text_parts: list[str] = []
        with fitz.open(path) as document:
            if document.page_count == 0:
                raise ValueError("PDF does not contain any pages.")

            for page in document:
                page_text = page.get_text("text")
                if page_text:
                    text_parts.append(page_text)

        extracted_text = sanitize_text("\n".join(text_parts))
        validation = validate_text(extracted_text)
        if not validation.is_valid:
            raise ValueError("; ".join(validation.errors))

        return extracted_text
    except Exception as exc:
        logger.exception("Failed to parse PDF resume: %s", exc.__class__.__name__)
        raise RuntimeError("Failed to parse PDF resume.") from exc
