"""FastAPI application for Career Copilot."""

from __future__ import annotations

import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .analyzer import analyze_match
from .models import ApplicationRecord
from .storage import ApplicationStore, StorageError

app = FastAPI(
    title="Career Copilot API",
    description="Analyze resume-to-job fit and track job applications.",
    version="1.0.0",
)


def get_store() -> ApplicationStore:
    return ApplicationStore(os.getenv("CAREER_COPILOT_DB_PATH", "career_copilot.db"))


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., min_length=20, description="Plain-text resume content.")
    job_description: str = Field(..., min_length=20, description="Plain-text job description.")


class AnalyzeResponse(BaseModel):
    match_score: int
    verdict: str
    matched_skills: list[str]
    missing_skills: list[str]
    keyword_gaps: list[str]
    resume_strengths: list[str]
    suggested_bullets: list[str]
    action_plan: list[str]


Status = Literal["saved", "applied", "screening", "interview", "offer", "rejected", "withdrawn"]


class ApplicationCreateRequest(BaseModel):
    company: str = Field(..., min_length=1)
    role: str = Field(..., min_length=1)
    status: Status = "saved"
    job_url: str = ""
    notes: str = ""


class ApplicationResponse(BaseModel):
    id: int | None
    company: str
    role: str
    status: Status
    job_url: str
    notes: str
    created_at: str
    updated_at: str


def _application_to_response(record: ApplicationRecord) -> ApplicationResponse:
    return ApplicationResponse(
        id=record.id,
        company=record.company,
        role=record.role,
        status=record.status,
        job_url=record.job_url,
        notes=record.notes,
        created_at=record.created_at,
        updated_at=record.updated_at,
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "career-copilot"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> dict[str, object]:
    report = analyze_match(request.resume_text, request.job_description)
    return report.to_dict()


@app.post("/applications", response_model=ApplicationResponse, status_code=201)
def create_application(request: ApplicationCreateRequest) -> ApplicationResponse:
    try:
        record = get_store().create(
            ApplicationRecord(
                company=request.company,
                role=request.role,
                status=request.status,
                job_url=request.job_url,
                notes=request.notes,
            )
        )
    except StorageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return _application_to_response(record)


@app.get("/applications", response_model=list[ApplicationResponse])
def list_applications(status: Status | None = None) -> list[ApplicationResponse]:
    try:
        records = get_store().list(status=status)
    except StorageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return [_application_to_response(record) for record in records]


@app.patch("/applications/{application_id}/status", response_model=ApplicationResponse)
def update_application_status(application_id: int, status: Status) -> ApplicationResponse:
    try:
        record = get_store().update_status(application_id, status)
    except StorageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if record is None:
        raise HTTPException(status_code=404, detail="Application not found.")
    return _application_to_response(record)


@app.delete("/applications/{application_id}")
def delete_application(application_id: int) -> dict[str, bool]:
    deleted = get_store().delete(application_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Application not found.")
    return {"deleted": True}
