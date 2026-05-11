"""Pydantic schemas for structured candidate scoring."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class RubricScore(BaseModel):
    """Score and short justification for one rubric category."""

    score: int = Field(ge=0, le=100)
    justification: str = Field(default="")


class CandidateScore(BaseModel):
    """Structured candidate score using the internship JD rubric."""

    skills_match: RubricScore
    experience_relevance: RubricScore
    education_and_certs: RubricScore
    projects_portfolio: RubricScore
    communication_quality: RubricScore
    weighted_total: float = Field(ge=0, le=100)
    recommendation: Literal["Hire", "Consider", "No Hire"]
