"""Gemini-backed job description parser agent."""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Protocol

from pydantic import ValidationError

from src.schemas.jd_schema import JobDescriptionRequirements
from src.security.validators import sanitize_text, validate_text


logger = logging.getLogger(__name__)


class LLMService(Protocol):
    """Minimal LLM interface required by the JD parser."""

    def generate(self, prompt: str) -> str:
        """Generate a text response for the given prompt."""


class JDParserAgent:
    """Extract structured requirements from raw job description text."""

    def __init__(self, llm_service: LLMService | None = None) -> None:
        """Initialize the parser with a reusable Gemini service."""

        if llm_service is None:
            from src.services.llm_service import GeminiService

            llm_service = GeminiService()
        self.llm_service = llm_service

    def parse(self, job_description: str) -> JobDescriptionRequirements:
        """Parse raw JD text into a validated Pydantic schema."""

        validation = validate_text(job_description)
        if not validation.is_valid:
            raise ValueError("; ".join(validation.errors))
        if validation.warnings:
            logger.warning("JD text contains validation warnings before parsing")

        prompt = self._build_prompt(sanitize_text(job_description))
        try:
            response_text = self.llm_service.generate(prompt)
            response_data = self._parse_json(response_text)
            return self._validate_schema(response_data)
        except (json.JSONDecodeError, ValidationError, ValueError) as exc:
            logger.exception("JD structured extraction returned invalid output")
            raise RuntimeError("JD parsing failed due to invalid structured output.") from exc
        except Exception as exc:
            logger.exception("JD parsing failed: %s", exc.__class__.__name__)
            raise RuntimeError("JD parsing failed.") from exc

    @staticmethod
    def _build_prompt(job_description: str) -> str:
        """Build a constrained prompt for JSON-only JD extraction."""

        return f"""
You are extracting structured requirements from a job description.

Return JSON only. Do not include markdown, commentary, or code fences.
Do not hallucinate missing fields.
Use empty lists when list information is missing.
Use an empty string when experience_required is missing.
Only include facts explicitly supported by the job description.

JSON schema:
{{
  "required_skills": ["string"],
  "preferred_skills": ["string"],
  "experience_required": "string",
  "education_requirements": ["string"],
  "certifications": ["string"],
  "responsibilities": ["string"]
}}

Job description:
{job_description}
""".strip()

    @staticmethod
    def _parse_json(response_text: str) -> dict[str, Any]:
        """Parse a Gemini JSON response safely."""

        cleaned = response_text.strip()
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)

        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            raise ValueError("JD parser response must be a JSON object.")
        return parsed

    @staticmethod
    def _validate_schema(data: dict[str, Any]) -> JobDescriptionRequirements:
        """Validate parsed JSON with Pydantic."""

        if hasattr(JobDescriptionRequirements, "model_validate"):
            return JobDescriptionRequirements.model_validate(data)
        return JobDescriptionRequirements.parse_obj(data)
