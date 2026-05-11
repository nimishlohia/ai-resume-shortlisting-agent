"""Pydantic schemas for structured candidate profile extraction."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    """Structured candidate information extracted from resume text."""

    candidate_name: str = Field(
        default="",
        description="Candidate name explicitly found in the resume.",
    )
    skills: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
