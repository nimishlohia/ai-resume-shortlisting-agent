"""Minimal Gemini Flash service wrapper using google-genai."""

from __future__ import annotations

import logging
import os

from dotenv import load_dotenv
from google import genai

logger = logging.getLogger(__name__)
DEFAULT_MODEL_NAME = "gemini-2.5-flash"


class GeminiService:
    """Reusable Gemini service for JD-aligned LLM calls."""

    def __init__(self) -> None:
        """Load the API key securely and initialize the Gemini client."""

        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            logger.error("GEMINI_API_KEY is not configured")
            raise ValueError("GEMINI_API_KEY is required.")

        self.client = genai.Client(api_key=api_key)
        self.model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL_NAME).strip()
        if not self.model:
            self.model = DEFAULT_MODEL_NAME

    def generate(self, prompt: str) -> str:
        """Generate a text response from the configured Gemini Flash model."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt.strip(),
            )
            return response.text or ""
        except Exception as exc:
            logger.exception(
                "Gemini generation failed for model %s: %s",
                self.model,
                exc.__class__.__name__,
            )
            raise RuntimeError(
                f"Gemini generation failed for model '{self.model}'."
            ) from exc
