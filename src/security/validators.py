"""Input validation helpers for uploaded resumes and JD text."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re

from src.security.prompt_injection import detect_prompt_injection


ALLOWED_FILE_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
MAX_TEXT_LENGTH = 100_000
PROMPT_INJECTION_KEYWORDS = (
    "ignore previous instructions",
    "ignore all previous instructions",
    "disregard previous instructions",
    "forget the instructions",
    "system prompt",
    "developer message",
    "reveal your instructions",
    "override instructions",
)


@dataclass(frozen=True)
class ValidationResult:
    """Simple structured validation result."""

    is_valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def validate_file_type(filename: str) -> ValidationResult:
    """Validate resume or JD upload file type by extension."""

    extension = Path(filename).suffix.lower()
    if not extension:
        return ValidationResult(False, ["File must include an extension."])
    if extension not in ALLOWED_FILE_EXTENSIONS:
        return ValidationResult(
            False,
            [
                "Unsupported file type. Allowed types: "
                + ", ".join(sorted(ALLOWED_FILE_EXTENSIONS))
            ],
        )
    return ValidationResult(True)


def validate_file_extension(filename: str) -> bool:
    """Return True when a file extension is allowed for resume ingestion."""

    return validate_file_type(filename).is_valid


def validate_file_size(file_path: str | Path) -> ValidationResult:
    """Validate uploaded resume file size before parsing."""

    path = Path(file_path)
    try:
        file_size = path.stat().st_size
    except OSError:
        return ValidationResult(False, ["File could not be accessed."])

    if file_size <= 0:
        return ValidationResult(False, ["File is empty."])
    if file_size > MAX_FILE_SIZE_BYTES:
        return ValidationResult(
            False,
            [f"File exceeds maximum size of {MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB."],
        )
    return ValidationResult(True)


def validate_resume_file(file_path: str | Path) -> ValidationResult:
    """Validate resume file extension and size."""

    path = Path(file_path)
    type_result = validate_file_type(path.name)
    size_result = validate_file_size(path)
    return ValidationResult(
        is_valid=type_result.is_valid and size_result.is_valid,
        errors=[*type_result.errors, *size_result.errors],
        warnings=[*type_result.warnings, *size_result.warnings],
    )


def validate_text(text: str, *, max_length: int = MAX_TEXT_LENGTH) -> ValidationResult:
    """Validate extracted text before model processing."""

    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(text, str):
        return ValidationResult(False, ["Input text must be a string."])

    cleaned = text.strip()
    if not cleaned:
        errors.append("Input text cannot be empty.")
    if len(cleaned) > max_length:
        errors.append(f"Input text exceeds maximum length of {max_length} characters.")
    if contains_prompt_injection(cleaned):
        warnings.append("Potential prompt injection keywords detected.")

    return ValidationResult(not errors, errors, warnings)


def validate_text_input(text: str) -> bool:
    """Return True when text is non-empty and safe for basic processing."""

    return validate_text(text).is_valid


def contains_prompt_injection(text: str) -> bool:
    """Detect basic prompt injection keyword patterns."""

    normalized = text.lower()
    return detect_prompt_injection(text) or any(
        keyword in normalized for keyword in PROMPT_INJECTION_KEYWORDS
    )


def sanitize_text(text: str) -> str:
    """Apply minimal sanitization for model-bound text."""

    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def validate_upload(filename: str, text: str) -> ValidationResult:
    """Validate upload filename and extracted text together."""

    file_result = validate_file_type(filename)
    text_result = validate_text(text)
    return ValidationResult(
        is_valid=file_result.is_valid and text_result.is_valid,
        errors=[*file_result.errors, *text_result.errors],
        warnings=[*file_result.warnings, *text_result.warnings],
    )
