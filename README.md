# Career Copilot

Career Copilot is a GitHub-ready portfolio project for software engineers who want a practical tool that helps them apply for jobs more strategically. It compares a resume against job descriptions, calculates a transparent match score, identifies missing keywords and skills, generates a focused improvement plan, and tracks job applications in SQLite.

This repository is designed to look strong to recruiters and hiring managers because it demonstrates backend engineering, API design, data modeling, testing, CLI design, Docker usage, CI, documentation, and product thinking.

## Why this project is useful

Most job seekers apply blindly. Career Copilot helps a candidate answer four important questions before applying:

1. How closely does my resume match this job description?
2. Which required skills are missing from my resume?
3. Which resume keywords should I add honestly?
4. What should I do this week to improve my chance of getting an interview?

## Features

- Resume-to-job match scoring
- Required and preferred skill extraction
- Keyword gap analysis
- Resume improvement suggestions
- Seven-day action plan generation
- Application tracker backed by SQLite
- REST API built with FastAPI
- Command-line interface for quick analysis
- Sample resume and job data
- Unit tests for the matching engine and storage layer
- Dockerfile and docker-compose setup
- GitHub Actions CI workflow

## Tech stack

- Python 3.11+
- FastAPI
- Pydantic
- SQLite
- Pytest
- Docker
- GitHub Actions

## Project structure

```text
career-copilot/
├── .github/workflows/ci.yml
├── data/
│   ├── sample_jobs.json
│   └── sample_resume.txt
├── docs/
│   └── ARCHITECTURE.md
├── src/career_copilot/
│   ├── analyzer.py
│   ├── api.py
│   ├── cli.py
│   ├── models.py
│   └── storage.py
├── tests/
│   ├── test_analyzer.py
│   └── test_storage.py
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

Run the API:

```bash
uvicorn career_copilot.api:app --reload
```

Open the interactive API docs:

```text
http://127.0.0.1:8000/docs
```

Run the CLI with the included sample data:

```bash
python -m career_copilot.cli analyze \
  --resume data/sample_resume.txt \
  --job data/sample_jobs.json \
  --job-index 0
```

Run tests:

```bash
pytest
```

Run with Docker:

```bash
docker compose up --build
```

## API examples

### Health check

```bash
curl http://127.0.0.1:8000/health
```

### Analyze a resume against a job

```bash
curl -X POST http://127.0.0.1:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Python FastAPI SQL Docker AWS CI/CD React",
    "job_description": "We need a backend engineer with Python, FastAPI, SQL, Docker, AWS, testing, and CI/CD experience."
  }'
```

### Add an application to the tracker

```bash
curl -X POST http://127.0.0.1:8000/applications \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Acme AI",
    "role": "Backend Engineer",
    "status": "applied",
    "job_url": "https://example.com/jobs/backend-engineer",
    "notes": "Applied after tailoring resume for FastAPI and AWS keywords."
  }'
```

## Recruiter-facing project highlights


> Career Copilot is a production-style Python/FastAPI application that helps job seekers compare resumes against job descriptions, identify missing skills, generate targeted improvement plans, and track job applications. The project includes a deterministic scoring engine, SQLite persistence, REST endpoints, a CLI, tests, Docker support, CI, and clear architecture documentation.

## Roadmap

- Add authentication for private application tracking
- Add PDF resume parsing
- Add browser extension for capturing job descriptions
- Add embedding-based semantic matching
- Add dashboard analytics for interview conversion rate
- Add export to CSV and Markdown

## License

MIT License. See [LICENSE](LICENSE).
