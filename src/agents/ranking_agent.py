"""Candidate ranking agent sorted by weighted score."""

from __future__ import annotations

import logging
from typing import Any


logger = logging.getLogger(__name__)


class RankingAgent:
    """Create a ranked shortlist from candidate scoring results."""

    def rank_candidates(self, candidate_scores: list[Any]) -> list[dict[str, Any]]:
        """Sort candidates by weighted_total descending and assign ranks."""

        try:
            deduplicated_candidates = self._deduplicate_by_name(candidate_scores)
            ranked_candidates = sorted(
                deduplicated_candidates,
                key=self._get_weighted_total,
                reverse=True,
            )
            return [
                {
                    "rank": index + 1,
                    "candidate_name": self._get_candidate_name(candidate),
                    "weighted_total": self._get_weighted_total(candidate),
                    "recommendation": self._get_recommendation(candidate),
                }
                for index, candidate in enumerate(ranked_candidates)
            ]
        except Exception as exc:
            logger.exception("Candidate ranking failed: %s", exc.__class__.__name__)
            raise RuntimeError("Candidate ranking failed.") from exc

    def _deduplicate_by_name(self, candidate_scores: list[Any]) -> list[Any]:
        """Keep only the highest-scoring result for each candidate name."""

        best_by_name: dict[str, Any] = {}
        for candidate in candidate_scores:
            candidate_name = self._get_candidate_name(candidate).casefold()
            existing = best_by_name.get(candidate_name)
            if existing is None or self._get_weighted_total(
                candidate
            ) > self._get_weighted_total(existing):
                best_by_name[candidate_name] = candidate
        return list(best_by_name.values())

    @staticmethod
    def _get_candidate_name(candidate: Any) -> str:
        """Read candidate name from a result dictionary or object."""

        if isinstance(candidate, dict):
            value = candidate.get("candidate_name", "")
        else:
            value = getattr(candidate, "candidate_name", "")
        return str(value).strip() or "Unknown Candidate"

    @staticmethod
    def _get_weighted_total(candidate: Any) -> float:
        """Read weighted_total from a result dictionary or object."""

        if isinstance(candidate, dict):
            value = candidate.get("weighted_total", 0)
        else:
            value = getattr(candidate, "weighted_total", 0)
        return float(value)

    @staticmethod
    def _get_recommendation(candidate: Any) -> str:
        """Read recommendation from a result dictionary or object."""

        if isinstance(candidate, dict):
            value = candidate.get("recommendation", "")
        else:
            value = getattr(candidate, "recommendation", "")
        return str(value).strip()
