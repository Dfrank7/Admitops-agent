from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class EducationHistory(BaseModel):
    institution: str = Field(..., min_length=2)
    degree: str = Field(..., min_length=2)
    field_of_study: str = Field(..., min_length=2)
    graduation_year: int = Field(..., ge=1990, le=2035)
    gpa: float = Field(..., ge=0.0, le=5.0)
    gpa_scale: float = Field(default=4.0, gt=0.0)


class LanguageScore(BaseModel):
    test_type: Literal["IELTS", "TOEFL", "DUOLINGO", "DELF", "TCF", "TEF"]
    overall_score: float = Field(..., gt=0.0)
    date_taken: str = Field(..., description="ISO date YYYY-MM-DD")


class StudentProfile(BaseModel):
    first_name: str = Field(..., min_length=1)
    last_name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=5)
    phone: str = Field(..., min_length=7)
    nationality: str = Field(..., min_length=2)
    target_program: str = Field(..., min_length=2)
    target_intake: str = Field(..., description="e.g. 'Fall 2027'")
    education: list[EducationHistory] = Field(..., min_length=1)
    language_scores: list[LanguageScore] = Field(default_factory=list)
    statement_of_purpose: str | None = None
