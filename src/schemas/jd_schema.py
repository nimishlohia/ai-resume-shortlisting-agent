"""Pydantic schemas for structured job description extraction."""

from __future__ import annotations

from pydantic import BaseModel, Field


class JobDescriptionRequirements(BaseModel):
    """Structured requirements extracted from a job description."""

    required_skills: list[str] = Field(
        default_factory=list,
        description="Must-have skills explicitly stated in the job description.",
    )
    preferred_skills: list[str] = Field(
        default_factory=list,
        description="Nice-to-have skills explicitly stated in the job description.",
    )
    experience_required: str = Field(
        default="",
        description="Experience requirement exactly supported by the job description.",
    )
    education_requirements: list[str] = Field(
        default_factory=list,
        description="Education requirements explicitly stated in the job description.",
    )
    certifications: list[str] = Field(
        default_factory=list,
        description="Certifications explicitly stated in the job description.",
    )
    responsibilities: list[str] = Field(
        default_factory=list,
        description="Role responsibilities explicitly stated in the job description.",
    )
