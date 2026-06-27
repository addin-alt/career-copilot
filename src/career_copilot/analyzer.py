"""Deterministic resume-to-job matching engine.

The implementation intentionally avoids external AI services so the project can
run locally, pass CI reliably, and remain easy for recruiters to evaluate.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

from .models import MatchReport, SkillEvidence

# A compact software-engineering skill taxonomy. The keys are normalized skill
# names, and each value contains a category plus common aliases that may appear
# in resumes or job descriptions.
SKILL_TAXONOMY: dict[str, dict[str, object]] = {
    "python": {"category": "language", "aliases": ["python", "python3"]},
    "javascript": {"category": "language", "aliases": ["javascript", "js", "ecmascript"]},
    "typescript": {"category": "language", "aliases": ["typescript", "ts"]},
    "java": {"category": "language", "aliases": ["java"]},
    "go": {"category": "language", "aliases": ["golang", " go "]},
    "c++": {"category": "language", "aliases": ["c++", "cpp"]},
    "react": {"category": "frontend", "aliases": ["react", "react.js", "reactjs"]},
    "next.js": {"category": "frontend", "aliases": ["next.js", "nextjs", "next js"]},
    "node.js": {"category": "backend", "aliases": ["node.js", "nodejs", "node js"]},
    "fastapi": {"category": "backend", "aliases": ["fastapi", "fast api"]},
    "django": {"category": "backend", "aliases": ["django"]},
    "flask": {"category": "backend", "aliases": ["flask"]},
    "rest api": {"category": "backend", "aliases": ["rest", "rest api", "restful"]},
    "graphql": {"category": "backend", "aliases": ["graphql", "graph ql"]},
    "sql": {"category": "database", "aliases": ["sql", "relational database"]},
    "postgresql": {"category": "database", "aliases": ["postgresql", "postgres"]},
    "mysql": {"category": "database", "aliases": ["mysql"]},
    "mongodb": {"category": "database", "aliases": ["mongodb", "mongo db"]},
    "redis": {"category": "database", "aliases": ["redis"]},
    "docker": {"category": "devops", "aliases": ["docker", "containerization", "containers"]},
    "kubernetes": {"category": "devops", "aliases": ["kubernetes", "k8s"]},
    "aws": {"category": "cloud", "aliases": ["aws", "amazon web services"]},
    "azure": {"category": "cloud", "aliases": ["azure", "microsoft azure"]},
    "gcp": {"category": "cloud", "aliases": ["gcp", "google cloud", "google cloud platform"]},
    "ci/cd": {"category": "devops", "aliases": ["ci/cd", "ci cd", "continuous integration", "continuous delivery"]},
    "git": {"category": "tooling", "aliases": ["git", "github", "gitlab"]},
    "linux": {"category": "tooling", "aliases": ["linux", "unix"]},
    "testing": {"category": "quality", "aliases": ["testing", "unit test", "unit testing", "pytest", "jest"]},
    "system design": {"category": "architecture", "aliases": ["system design", "distributed systems", "scalability"]},
    "microservices": {"category": "architecture", "aliases": ["microservices", "micro services"]},
    "machine learning": {"category": "data", "aliases": ["machine learning", "ml", "scikit-learn", "pytorch", "tensorflow"]},
    "data structures": {"category": "fundamentals", "aliases": ["data structures", "algorithms", "dsa"]},
    "agile": {"category": "process", "aliases": ["agile", "scrum", "kanban"]},
}

STOPWORDS = {
    "and",
    "or",
    "the",
    "a",
    "an",
    "to",
    "of",
    "in",
    "for",
    "with",
    "on",
    "by",
    "from",
    "as",
    "is",
    "are",
    "be",
    "we",
    "you",
    "our",
    "your",
    "will",
    "that",
    "this",
    "team",
    "role",
    "engineer",
    "software",
    "candidate",
    "experience",
    "work",
    "build",
    "building",
    "using",
    "strong",
    "preferred",
    "required",
    "requirements",
    "responsibilities",
}

REQUIRED_PATTERNS = re.compile(
    r"(?:required|must have|must-have|requirements|need(?:ed)?|you have|proficiency in)(?P<section>[^.\n]+)",
    re.IGNORECASE,
)

PREFERRED_PATTERNS = re.compile(
    r"(?:preferred|nice to have|bonus|plus|familiarity with)(?P<section>[^.\n]+)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class TextProfile:
    skills: dict[str, SkillEvidence]
    keywords: Counter[str]


def normalize_text(text: str) -> str:
    """Normalize text while preserving characters common in technology names."""

    lowered = text.lower()
    lowered = lowered.replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", lowered).strip()


def tokenize(text: str) -> list[str]:
    """Tokenize text into meaningful words for keyword coverage analysis."""

    tokens = re.findall(r"[a-z][a-z0-9+#./-]{1,}", normalize_text(text))
    return [token.strip(".,;:()[]{}") for token in tokens if token not in STOPWORDS]


def _alias_matches(text: str, alias: str) -> bool:
    alias_norm = normalize_text(alias)
    if alias_norm.strip() == "go":
        return bool(re.search(r"\bgo\b|\bgolang\b", text))
    escaped = re.escape(alias_norm.strip())
    return bool(re.search(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", text))


def extract_skills(text: str) -> dict[str, SkillEvidence]:
    """Extract known software-engineering skills from text."""

    normalized = f" {normalize_text(text)} "
    found: dict[str, SkillEvidence] = {}
    for skill, meta in SKILL_TAXONOMY.items():
        aliases = meta["aliases"]
        evidence = tuple(alias for alias in aliases if _alias_matches(normalized, str(alias)))
        if evidence:
            found[skill] = SkillEvidence(
                skill=skill,
                category=str(meta["category"]),
                evidence=evidence,
            )
    return found


def build_text_profile(text: str) -> TextProfile:
    """Create a normalized profile containing skills and keyword frequencies."""

    return TextProfile(skills=extract_skills(text), keywords=Counter(tokenize(text)))


def _skills_from_pattern(job_description: str, pattern: re.Pattern[str]) -> set[str]:
    skills: set[str] = set()
    for match in pattern.finditer(job_description):
        section = match.group("section")
        skills.update(extract_skills(section).keys())
    return skills


def infer_required_and_preferred_skills(job_description: str) -> tuple[set[str], set[str]]:
    """Infer required and preferred skills from a job description.

    If the job description does not clearly label requirements, all detected
    skills are treated as required. This avoids returning an artificially high
    score for vague descriptions.
    """

    all_skills = set(extract_skills(job_description))
    required = _skills_from_pattern(job_description, REQUIRED_PATTERNS)
    preferred = _skills_from_pattern(job_description, PREFERRED_PATTERNS)

    if not required:
        required = all_skills - preferred
    if not required and all_skills:
        required = all_skills

    preferred = preferred - required
    return required, preferred


def keyword_gap(resume_keywords: Counter[str], job_keywords: Counter[str], limit: int = 10) -> tuple[str, ...]:
    """Return important job keywords that are absent or underrepresented in the resume."""

    gaps: list[str] = []
    for keyword, count in job_keywords.most_common():
        if keyword in STOPWORDS or len(keyword) < 3:
            continue
        if resume_keywords[keyword] == 0:
            gaps.append(keyword)
        elif count >= 3 and resume_keywords[keyword] < max(1, count // 2):
            gaps.append(keyword)
        if len(gaps) == limit:
            break
    return tuple(gaps)


def score_match(
    resume_skills: Iterable[str],
    required_skills: Iterable[str],
    preferred_skills: Iterable[str],
    keyword_coverage: float,
) -> int:
    """Compute a transparent score from required, preferred, and keyword signals."""

    resume = set(resume_skills)
    required = set(required_skills)
    preferred = set(preferred_skills)

    required_score = 1.0 if not required else len(resume & required) / len(required)
    preferred_score = 1.0 if not preferred else len(resume & preferred) / len(preferred)

    score = (required_score * 70) + (preferred_score * 15) + (keyword_coverage * 15)
    return max(0, min(100, round(score)))


def _verdict(score: int) -> str:
    if score >= 85:
        return "Strong match: apply now after a light resume tailoring pass."
    if score >= 70:
        return "Good match: apply after adding truthful evidence for missing keywords."
    if score >= 50:
        return "Partial match: apply selectively and close the highest-impact gaps first."
    return "Low match: build project evidence or target a closer role before applying."


def _resume_strengths(matched_skills: Iterable[str]) -> tuple[str, ...]:
    by_category: dict[str, list[str]] = {}
    for skill in matched_skills:
        category = str(SKILL_TAXONOMY[skill]["category"])
        by_category.setdefault(category, []).append(skill)

    strengths = []
    for category, skills in sorted(by_category.items()):
        visible = ", ".join(sorted(skills)[:4])
        strengths.append(f"Shows relevant {category} experience through {visible}.")
    return tuple(strengths[:5])


def _suggested_bullets(matched_skills: set[str], missing_skills: set[str]) -> tuple[str, ...]:
    bullets: list[str] = []
    if matched_skills:
        stack = ", ".join(sorted(matched_skills)[:5])
        bullets.append(
            f"Built and maintained production-style features using {stack}, emphasizing reliability, testability, and measurable user impact."
        )
    if "testing" in matched_skills or "ci/cd" in matched_skills:
        bullets.append(
            "Improved delivery quality by adding automated tests and CI checks that reduced regression risk before deployment."
        )
    if "docker" in matched_skills or "kubernetes" in matched_skills:
        bullets.append(
            "Containerized application services and documented repeatable local setup to improve developer onboarding speed."
        )
    if missing_skills:
        top_gap = ", ".join(sorted(missing_skills)[:3])
        bullets.append(
            f"Add only truthful evidence for {top_gap}; do not list these skills unless you can connect them to a project, course, or work result."
        )
    return tuple(bullets[:4])


def _action_plan(missing_skills: set[str], keyword_gaps_: tuple[str, ...], score: int) -> tuple[str, ...]:
    gaps = sorted(missing_skills)
    plan = [
        "Day 1: Tailor the resume summary to mirror the target role title and top responsibilities.",
        "Day 2: Rewrite two project bullets using action, technical scope, and measurable outcome.",
    ]
    if gaps:
        plan.append(f"Day 3: Build or document one small proof-of-skill for: {', '.join(gaps[:3])}.")
    if keyword_gaps_:
        plan.append(f"Day 4: Add truthful missing keywords where supported by experience: {', '.join(keyword_gaps_[:5])}.")
    plan.extend(
        [
            "Day 5: Add a focused GitHub README section that explains architecture, trade-offs, and testing.",
            "Day 6: Apply to 5-8 close-match roles and track every status change.",
            "Day 7: Review response rate and adjust targeting based on which roles produced callbacks.",
        ]
    )
    if score < 50:
        plan.append("Priority: target adjacent roles while building stronger evidence for the top missing requirements.")
    return tuple(plan[:8])


def analyze_match(resume_text: str, job_description: str) -> MatchReport:
    """Analyze resume/job fit and return a structured match report."""

    resume_profile = build_text_profile(resume_text)
    job_profile = build_text_profile(job_description)
    required, preferred = infer_required_and_preferred_skills(job_description)

    resume_skills = set(resume_profile.skills)
    job_skills = set(job_profile.skills)
    matched = resume_skills & job_skills
    missing = (required | preferred) - resume_skills

    job_keyword_count = sum(job_profile.keywords.values()) or 1
    covered_keywords = sum(
        count for keyword, count in job_profile.keywords.items() if resume_profile.keywords[keyword] > 0
    )
    keyword_coverage = covered_keywords / job_keyword_count
    gaps = keyword_gap(resume_profile.keywords, job_profile.keywords)

    score = score_match(resume_skills, required, preferred, keyword_coverage)

    return MatchReport(
        match_score=score,
        verdict=_verdict(score),
        matched_skills=tuple(sorted(matched)),
        missing_skills=tuple(sorted(missing)),
        keyword_gaps=gaps,
        resume_strengths=_resume_strengths(matched),
        suggested_bullets=_suggested_bullets(matched, missing),
        action_plan=_action_plan(missing, gaps, score),
    )
