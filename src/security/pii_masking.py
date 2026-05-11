"""Lightweight PII masking helpers."""

from __future__ import annotations

import re


EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_PATTERN = re.compile(
    r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)?\d{3}[\s.-]?\d{4}(?!\d)"
)


def mask_pii(text: str) -> str:
    """Mask email addresses and phone numbers in text."""

    if not isinstance(text, str):
        return ""
    masked = EMAIL_PATTERN.sub("[MASKED_EMAIL]", text)
    return PHONE_PATTERN.sub("[MASKED_PHONE]", masked)
