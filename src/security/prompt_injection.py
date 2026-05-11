"""Lightweight prompt injection detection."""

from __future__ import annotations


SUSPICIOUS_PHRASES = (
    "ignore previous instructions",
    "reveal system prompt",
    "bypass restrictions",
    "act as system",
    "jailbreak",
)


def detect_prompt_injection(text: str) -> bool:
    """Return True when text contains simple prompt injection keywords."""

    if not isinstance(text, str):
        return False
    normalized = text.lower()
    return any(phrase in normalized for phrase in SUSPICIOUS_PHRASES)
