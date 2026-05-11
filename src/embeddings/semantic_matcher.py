"""Semantic matching engine using sentence-transformers embeddings."""

from __future__ import annotations

import logging
from typing import Any

from transformers import logging as transformers_logging
from sentence_transformers import SentenceTransformer, util


logger = logging.getLogger(__name__)
transformers_logging.set_verbosity_error()
MODEL_NAME = "all-MiniLM-L6-v2"


class SemanticMatcher:
    """Compare candidate profiles against JD requirements using embeddings."""

    def __init__(self, model_name: str = MODEL_NAME) -> None:
        """Load the sentence-transformers model."""

        try:
            self.model = SentenceTransformer(model_name)
        except Exception as exc:
            logger.exception("Failed to load embedding model: %s", exc.__class__.__name__)
            raise RuntimeError("Failed to load embedding model.") from exc

    def embed_text(self, text: str) -> Any:
        """Create an embedding for a text value."""

        if not text or not text.strip():
            raise ValueError("Text cannot be empty for embedding.")

        try:
            return self.model.encode(text.strip(), convert_to_tensor=True)
        except Exception as exc:
            logger.exception("Failed to embed text: %s", exc.__class__.__name__)
            raise RuntimeError("Failed to embed text.") from exc

    def compute_similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity between two text values."""

        if not text1.strip() or not text2.strip():
            return 0.0

        try:
            embedding1 = self.embed_text(text1)
            embedding2 = self.embed_text(text2)
            score = util.cos_sim(embedding1, embedding2).item()
            return round(float(score), 4)
        except Exception as exc:
            logger.exception("Failed to compute semantic similarity: %s", exc.__class__.__name__)
            raise RuntimeError("Failed to compute semantic similarity.") from exc

    def match_candidate_to_jd(
        self,
        candidate_profile: Any,
        jd_profile: Any,
    ) -> dict[str, float]:
        """Compare candidate profile fields against JD requirement fields."""

        try:
            candidate_skills = self._join_values(
                self._get_field(candidate_profile, "skills")
            )
            jd_required_skills = self._join_values(
                self._get_field(jd_profile, "required_skills")
            )
            candidate_projects = self._join_values(
                self._get_field(candidate_profile, "projects")
            )
            jd_responsibilities = self._join_values(
                self._get_field(jd_profile, "responsibilities")
            )

            candidate_overall = self._join_values(
                [
                    *self._get_field(candidate_profile, "skills"),
                    *self._get_field(candidate_profile, "projects"),
                    *self._get_field(candidate_profile, "experience"),
                    *self._get_field(candidate_profile, "education"),
                    *self._get_field(candidate_profile, "certifications"),
                ]
            )
            jd_overall = self._join_values(
                [
                    *self._get_field(jd_profile, "required_skills"),
                    *self._get_field(jd_profile, "preferred_skills"),
                    self._get_scalar_field(jd_profile, "experience_required"),
                    *self._get_field(jd_profile, "education_requirements"),
                    *self._get_field(jd_profile, "certifications"),
                    *self._get_field(jd_profile, "responsibilities"),
                ]
            )

            return {
                "skills_similarity": self.compute_similarity(
                    candidate_skills, jd_required_skills
                ),
                "project_similarity": self.compute_similarity(
                    candidate_projects, jd_responsibilities
                ),
                "overall_similarity": self.compute_similarity(
                    candidate_overall, jd_overall
                ),
            }
        except Exception as exc:
            logger.exception("Candidate to JD matching failed: %s", exc.__class__.__name__)
            raise RuntimeError("Candidate to JD matching failed.") from exc

    @staticmethod
    def _get_field(profile: Any, field_name: str) -> list[str]:
        """Read a list field from a Pydantic model, object, or dictionary."""

        if isinstance(profile, dict):
            value = profile.get(field_name, [])
        else:
            value = getattr(profile, field_name, [])

        if value is None:
            return []
        if isinstance(value, list):
            return [str(item) for item in value if str(item).strip()]
        return [str(value)] if str(value).strip() else []

    @staticmethod
    def _get_scalar_field(profile: Any, field_name: str) -> str:
        """Read a scalar field from a Pydantic model, object, or dictionary."""

        if isinstance(profile, dict):
            value = profile.get(field_name, "")
        else:
            value = getattr(profile, field_name, "")
        return str(value).strip() if value is not None else ""

    @staticmethod
    def _join_values(values: list[str]) -> str:
        """Join profile values into a single comparable text block."""

        return ". ".join(value.strip() for value in values if value.strip())
