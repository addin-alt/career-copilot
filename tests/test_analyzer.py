from career_copilot.analyzer import analyze_match, extract_skills, infer_required_and_preferred_skills, score_match


def test_extract_skills_detects_aliases():
    text = "Built RESTful services with Python, Fast API, Postgres, CI CD, and Docker."
    skills = extract_skills(text)
    assert "python" in skills
    assert "fastapi" in skills
    assert "postgresql" in skills
    assert "ci/cd" in skills
    assert "docker" in skills


def test_infer_required_and_preferred_skills():
    job = "Required experience with Python, SQL, and Docker. Preferred experience with AWS and Redis."
    required, preferred = infer_required_and_preferred_skills(job)
    assert {"python", "sql", "docker"}.issubset(required)
    assert {"aws", "redis"}.issubset(preferred)


def test_score_match_rewards_required_skill_coverage():
    score = score_match(
        resume_skills={"python", "sql", "docker"},
        required_skills={"python", "sql", "docker"},
        preferred_skills={"aws"},
        keyword_coverage=0.50,
    )
    assert score >= 75


def test_analyze_match_returns_actionable_report():
    resume = "Python FastAPI SQL Docker pytest CI/CD REST API PostgreSQL"
    job = "Required experience with Python, FastAPI, SQL, Docker, testing, and CI/CD. Preferred AWS and Redis."
    report = analyze_match(resume, job)
    assert report.match_score >= 70
    assert "python" in report.matched_skills
    assert "aws" in report.missing_skills
    assert report.suggested_bullets
    assert report.action_plan
