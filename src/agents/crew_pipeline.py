"""Simple CrewAI sequential pipeline for resume shortlisting."""

from __future__ import annotations

import logging
from typing import Any


logger = logging.getLogger(__name__)


class CrewPipeline:
    """Orchestrate the JD-aligned shortlisting workflow sequentially."""

    def __init__(self) -> None:
        """Initialize pipeline modules and mark the CrewAI process as sequential."""

        from crewai import Process

        from src.agents.jd_agent import JDParserAgent
        from src.agents.ranking_agent import RankingAgent
        from src.agents.resume_agent import ResumeProfileAgent
        from src.agents.scoring_agent import ScoringAgent
        from src.embeddings.semantic_matcher import SemanticMatcher

        self.process = Process.sequential
        self.jd_agent = JDParserAgent()
        self.resume_agent = ResumeProfileAgent()
        self.semantic_matcher = SemanticMatcher()
        self.scoring_agent = ScoringAgent()
        self.ranking_agent = RankingAgent()

    def run_pipeline(self, jd_text: str, resume_texts: list[str]) -> list[dict[str, Any]]:
        """Run JD parsing, resume parsing, matching, scoring, and ranking."""

        if not jd_text or not jd_text.strip():
            raise ValueError("Job description text is required.")
        if not resume_texts:
            raise ValueError("At least one resume is required.")

        try:
            jd_profile = self.jd_agent.parse(jd_text)
            scored_candidates: list[dict[str, Any]] = []

            for index, resume_text in enumerate(resume_texts, start=1):
                candidate_profile = self.resume_agent.parse(resume_text)
                semantic_scores = self.semantic_matcher.match_candidate_to_jd(
                    candidate_profile,
                    jd_profile,
                )
                candidate_score = self.scoring_agent.score_candidate(
                    jd_profile,
                    candidate_profile,
                    semantic_scores,
                )

                score_data = self._to_dict(candidate_score)
                candidate_name = candidate_profile.candidate_name or f"Candidate {index}"
                scored_candidates.append(
                    {
                        "candidate_name": candidate_name,
                        "weighted_total": score_data["weighted_total"],
                        "recommendation": score_data["recommendation"],
                        "semantic_scores": semantic_scores,
                        **score_data,
                    }
                )

            ranked_summary = self.ranking_agent.rank_candidates(scored_candidates)
            return self._attach_ranks(scored_candidates, ranked_summary)
        except Exception as exc:
            logger.exception("CrewAI sequential pipeline failed: %s", exc.__class__.__name__)
            raise RuntimeError("Shortlisting pipeline failed.") from exc

    @staticmethod
    def _to_dict(value: Any) -> dict[str, Any]:
        """Convert Pydantic models or dictionaries to plain dictionaries."""

        if isinstance(value, dict):
            return value
        if hasattr(value, "model_dump"):
            return value.model_dump()
        if hasattr(value, "dict"):
            return value.dict()
        raise ValueError("Pipeline output could not be serialized.")

    @staticmethod
    def _attach_ranks(
        scored_candidates: list[dict[str, Any]],
        ranked_summary: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Attach rank values while preserving scoring breakdown details."""

        ranked_candidates: list[dict[str, Any]] = []
        remaining = scored_candidates.copy()

        for summary in ranked_summary:
            for candidate in remaining:
                if (
                    candidate["candidate_name"] == summary["candidate_name"]
                    and candidate["weighted_total"] == summary["weighted_total"]
                ):
                    ranked_candidates.append({**candidate, "rank": summary["rank"]})
                    remaining.remove(candidate)
                    break

        return ranked_candidates


def run_pipeline(jd_text: str, resume_texts: list[str]) -> list[dict[str, Any]]:
    """Run the default CrewAI sequential shortlisting pipeline."""

    return CrewPipeline().run_pipeline(jd_text, resume_texts)
