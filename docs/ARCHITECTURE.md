# Architecture

Career Copilot is intentionally small, deterministic, and easy to run locally. The goal is to demonstrate production-style engineering without requiring paid APIs or hidden infrastructure.

## Components

```text
Client / CLI
    |
    v
FastAPI API  ---->  Analyzer Engine
    |
    v
SQLite Application Store
```

## Analyzer engine

The analyzer lives in `src/career_copilot/analyzer.py`. It performs four steps:

1. Normalizes resume and job description text.
2. Extracts skills using a compact software-engineering taxonomy.
3. Infers required and preferred skills from job-description wording.
4. Produces a score, gaps, suggested bullets, and a seven-day action plan.

The scoring formula is intentionally transparent:

```text
70% required-skill coverage
15% preferred-skill coverage
15% keyword coverage
```

This makes results explainable and testable. It also avoids pretending to make hiring decisions with an opaque model.

## Storage layer

The storage layer lives in `src/career_copilot/storage.py`. It uses SQLite through Python's standard library and stores application records with status transitions.

Supported statuses:

- saved
- applied
- screening
- interview
- offer
- rejected
- withdrawn

## API layer

The API layer lives in `src/career_copilot/api.py` and exposes:

- `GET /health`
- `POST /analyze`
- `POST /applications`
- `GET /applications`
- `PATCH /applications/{application_id}/status`
- `DELETE /applications/{application_id}`

## CLI layer

The CLI lives in `src/career_copilot/cli.py` and supports:

- Analyze resume/job fit
- Add tracked applications
- List tracked applications

## Design trade-offs

### Why deterministic matching?

Deterministic matching is easier to test, explain, and run locally. For a portfolio project, this is valuable because reviewers can inspect the algorithm and understand the system without API keys.

### Why SQLite?

SQLite is enough for a local productivity tool and keeps the setup simple. The repository could later evolve to PostgreSQL using a repository interface.

### Why FastAPI?

FastAPI provides a clean developer experience, generated OpenAPI docs, type-driven request validation, and strong alignment with modern Python backend roles.

## Future improvements

- Add PDF parsing for uploaded resumes.
- Add semantic similarity using embeddings.
- Add account authentication.
- Add CSV export.
- Add role clustering and search analytics.
