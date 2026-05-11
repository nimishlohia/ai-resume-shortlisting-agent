"""Gemini-backed scoring agent using the mandatory internship rubric."""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Protocol

from pydantic import ValidationError

from src.schemas.scoring_schema import CandidateScore


logger = logging.getLogger(__name__)


RUBRIC_WEIGHTS = {
    "skills_match": 0.30,
    "experience_relevance": 0.25,
    "education_and_certs": 0.15,
    "projects_portfolio": 0.20,
    "communication_quality": 0.10,
}


class LLMService(Protocol):
    """Minimal LLM interface required by the scoring agent."""

    def generate(self, prompt: str) -> str:
        """Generate a text response for the given prompt."""


class ScoringAgent:
    """Produce structured candidate scores with the fixed JD rubric."""

    def __init__(self, llm_service: LLMService | None = None) -> None:
        """Initialize the scoring agent with a reusable Gemini service."""

        if llm_service is None:
            from src.services.llm_service import GeminiService

            llm_service = GeminiService()
        self.llm_service = llm_service

    def score(
        self,
        jd_profile: Any,
        candidate_profile: Any,
        semantic_similarity_scores: dict[str, float],
    ) -> CandidateScore:
        """Score a candidate against a JD using the mandatory rubric."""

        prompt = self._build_prompt(
            jd_profile,
            candidate_profile,
            semantic_similarity_scores,
        )
        try:
            response_text = self.llm_service.generate(prompt)
            response_data = self._parse_json(response_text)
            response_data = self._normalize_score_data(response_data)
            score = self._validate_schema(response_data)
            self._validate_weighted_total(score)
            return score
        except (json.JSONDecodeError, ValidationError, ValueError) as exc:
            logger.exception("Scoring agent returned invalid structured output")
            raise RuntimeError(
                "Candidate scoring failed due to invalid structured output."
            ) from exc
        except Exception as exc:
            logger.exception("Candidate scoring failed: %s", exc.__class__.__name__)
            raise RuntimeError("Candidate scoring failed.") from exc

    def score_candidate(
        self,
        jd_profile: Any,
        candidate_profile: Any,
        semantic_scores: dict[str, float],
    ) -> CandidateScore:
        """Score a candidate with the mandatory internship JD rubric."""

        return self.score(jd_profile, candidate_profile, semantic_scores)

    @staticmethod
    def _build_prompt(
        jd_profile: Any,
        candidate_profile: Any,
        semantic_similarity_scores: dict[str, float],
    ) -> str:
        """Build a constrained JSON-only scoring prompt."""

        return f"""
You are scoring a candidate for a job using the mandatory internship rubric.

Return JSON only. Do not include markdown, commentary, or code fences.
Do not hallucinate missing information.
Use evidence from the candidate profile only.
Use the JD profile and semantic similarity scores only as evaluation context.
Each category score must be on a 0 to 10 scale. Decimals are allowed.
Each justification must be one short sentence.
weighted_total must also be on a 0 to 10 scale and use exactly these weights:
- Skills Match: 30%
- Experience Relevance: 25%
- Education & Certifications: 15%
- Projects / Portfolio: 20%
- Communication Quality: 10%
Experience Relevance should give partial credit for internships, projects, technical leadership, and club technical work when full-time experience is limited.

Recommendation must be exactly one of:
- Hire
- Consider
- No Hire
Use these thresholds:
- weighted_total >= 8: Hire
- weighted_total >= 6 and < 8: Consider
- weighted_total < 6: No Hire

JSON schema:
{{
  "skills_match": {{"score": 0, "justification": "string"}},
  "experience_relevance": {{"score": 0, "justification": "string"}},
  "education_and_certs": {{"score": 0, "justification": "string"}},
  "projects_portfolio": {{"score": 0, "justification": "string"}},
  "communication_quality": {{"score": 0, "justification": "string"}},
  "weighted_total": 0,
  "recommendation": "Hire | Consider | No Hire"
}}

JD profile:
{ScoringAgent._to_json(jd_profile)}

Candidate profile:
{ScoringAgent._to_json(candidate_profile)}

Semantic similarity scores:
{ScoringAgent._to_json(semantic_similarity_scores)}
""".strip()

    @staticmethod
    def _parse_json(response_text: str) -> dict[str, Any]:
        """Parse a Gemini JSON response safely."""

        cleaned = response_text.strip()
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)

        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            raise ValueError("Scoring response must be a JSON object.")
        return parsed

    @staticmethod
    def _normalize_score_data(data: dict[str, Any]) -> dict[str, Any]:
        """Normalize rubric scores and recommendation to the 0-10 JD scale."""

        normalized = dict(data)
        for field_name in RUBRIC_WEIGHTS:
            score_block = dict(normalized.get(field_name, {}))
            score_block["score"] = ScoringAgent._normalize_score_value(
                score_block.get("score", 0)
            )
            normalized[field_name] = score_block

        weighted_total = ScoringAgent._calculate_weighted_total(normalized)
        normalized["weighted_total"] = weighted_total
        normalized["recommendation"] = ScoringAgent._recommendation_for_total(
            weighted_total
        )
        return normalized

    @staticmethod
    def _normalize_score_value(value: Any) -> float:
        """Convert model scores from 0-100 or 0-10 into a 0-10 integer score."""

        score = float(value)
        if score > 10:
            score = score / 10
        return int(round(max(0.0, min(score, 10.0))))

    @staticmethod
    def _calculate_weighted_total(data: dict[str, Any]) -> float:
        """Calculate the rubric weighted total on a 0-10 scale."""

        total = 0.0
        for field_name, weight in RUBRIC_WEIGHTS.items():
            total += float(data[field_name]["score"]) * weight
        return round(total, 2)

    @staticmethod
    def _recommendation_for_total(weighted_total: float) -> str:
        """Return the JD recommendation category for a 0-10 total."""

        if weighted_total >= 8:
            return "Hire"
        if weighted_total >= 6:
            return "Consider"
        return "No Hire"

    @staticmethod
    def _validate_schema(data: dict[str, Any]) -> CandidateScore:
        """Validate parsed JSON with Pydantic."""

        if hasattr(CandidateScore, "model_validate"):
            return CandidateScore.model_validate(data)
        return CandidateScore.parse_obj(data)

    @staticmethod
    def _validate_weighted_total(score: CandidateScore) -> None:
        """Reject weighted totals that do not match the mandatory rubric."""

        expected_total = (
            score.skills_match.score * RUBRIC_WEIGHTS["skills_match"]
            + score.experience_relevance.score
            * RUBRIC_WEIGHTS["experience_relevance"]
            + score.education_and_certs.score
            * RUBRIC_WEIGHTS["education_and_certs"]
            + score.projects_portfolio.score
            * RUBRIC_WEIGHTS["projects_portfolio"]
            + score.communication_quality.score
            * RUBRIC_WEIGHTS["communication_quality"]
        )
        if abs(float(score.weighted_total) - expected_total) > 0.05:
            raise ValueError("Weighted total does not match rubric weights.")

    @staticmethod
    def _to_json(value: Any) -> str:
        """Serialize Pydantic models, dictionaries, and simple objects for prompts."""

        if hasattr(value, "model_dump"):
            data = value.model_dump()
        elif hasattr(value, "dict"):
            data = value.dict()
        else:
            data = value
        return json.dumps(data, ensure_ascii=True, default=str)
