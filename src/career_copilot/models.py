"""Shared data models for Career Copilot."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal

ApplicationStatus = Literal[
    "saved",
    "applied",
    "screening",
    "interview",
    "offer",
    "rejected",
    "withdrawn",
]


@dataclass(frozen=True)
class SkillEvidence:
    """Represents a detected skill and the phrases that triggered it."""

    skill: str
    category: str
    evidence: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class MatchReport:
    """Structured result returned by the matching engine."""

    match_score: int
    verdict: str
    matched_skills: tuple[str, ...]
    missing_skills: tuple[str, ...]
    keyword_gaps: tuple[str, ...]
    resume_strengths: tuple[str, ...]
    suggested_bullets: tuple[str, ...]
    action_plan: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "match_score": self.match_score,
            "verdict": self.verdict,
            "matched_skills": list(self.matched_skills),
            "missing_skills": list(self.missing_skills),
            "keyword_gaps": list(self.keyword_gaps),
            "resume_strengths": list(self.resume_strengths),
            "suggested_bullets": list(self.suggested_bullets),
            "action_plan": list(self.action_plan),
        }


@dataclass(frozen=True)
class ApplicationRecord:
    """A job application tracked by the local SQLite database."""

    company: str
    role: str
    status: ApplicationStatus = "saved"
    job_url: str = ""
    notes: str = ""
    id: int | None = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
