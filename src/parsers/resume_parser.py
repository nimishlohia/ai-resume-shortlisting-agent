"""Unified resume parsing interface for PDF and DOCX files."""

from __future__ import annotations

import logging
from pathlib import Path

from src.security.validators import validate_resume_file


logger = logging.getLogger(__name__)


class ResumeParser:
    """Unified resume parser for supported PDF and DOCX files."""

    def parse(self, file_path: str | Path) -> str:
        """Validate and extract plain text from a supported resume file."""

        return parse_resume(file_path)


def parse_resume(file_path: str | Path) -> str:
    """Validate and extract plain text from a supported resume file."""

    path = Path(file_path)
    validation = validate_resume_file(path)
    if not validation.is_valid:
        raise ValueError("; ".join(validation.errors))

    extension = path.suffix.lower()
    try:
        if extension == ".txt":
            return path.read_text(encoding="utf-8", errors="replace")
        if extension == ".pdf":
            from src.parsers.pdf_parser import extract_text_from_pdf

            return extract_text_from_pdf(path)
        if extension == ".docx":
            from src.parsers.docx_parser import extract_text_from_docx

            return extract_text_from_docx(path)
    except Exception as exc:
        logger.exception("Resume parsing failed: %s", exc.__class__.__name__)
        raise RuntimeError("Resume parsing failed.") from exc

    raise ValueError("Unsupported resume file type.")
