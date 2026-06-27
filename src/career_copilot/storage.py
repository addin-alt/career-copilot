"""SQLite storage for the application tracker."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterable
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .models import ApplicationRecord, ApplicationStatus

DEFAULT_DB_PATH = os.getenv("CAREER_COPILOT_DB_PATH", "career_copilot.db")
VALID_STATUSES = {"saved", "applied", "screening", "interview", "offer", "rejected", "withdrawn"}


class StorageError(ValueError):
    """Raised when an application record cannot be stored safely."""


class ApplicationStore:
    """Small SQLite repository for job application records."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.init_db()

    @contextmanager
    def _connect(self) -> Iterable[sqlite3.Connection]:
        self.db_path.parent.mkdir(parents=True, exist_ok=True) if self.db_path.parent != Path(".") else None
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company TEXT NOT NULL,
                    role TEXT NOT NULL,
                    status TEXT NOT NULL,
                    job_url TEXT NOT NULL DEFAULT '',
                    notes TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def create(self, record: ApplicationRecord) -> ApplicationRecord:
        self._validate(record.company, record.role, record.status)
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO applications (company, role, status, job_url, notes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (record.company, record.role, record.status, record.job_url, record.notes, now, now),
            )
            new_id = int(cursor.lastrowid)
        return ApplicationRecord(
            id=new_id,
            company=record.company,
            role=record.role,
            status=record.status,
            job_url=record.job_url,
            notes=record.notes,
            created_at=now,
            updated_at=now,
        )

    def list(self, status: ApplicationStatus | None = None) -> list[ApplicationRecord]:
        params: tuple[Any, ...] = ()
        query = "SELECT * FROM applications"
        if status is not None:
            if status not in VALID_STATUSES:
                raise StorageError(f"Invalid status: {status}")
            query += " WHERE status = ?"
            params = (status,)
        query += " ORDER BY updated_at DESC, id DESC"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._row_to_record(row) for row in rows]

    def update_status(self, application_id: int, status: ApplicationStatus) -> ApplicationRecord | None:
        if status not in VALID_STATUSES:
            raise StorageError(f"Invalid status: {status}")
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                "UPDATE applications SET status = ?, updated_at = ? WHERE id = ?",
                (status, now, application_id),
            )
            row = conn.execute("SELECT * FROM applications WHERE id = ?", (application_id,)).fetchone()
        return self._row_to_record(row) if row else None

    def delete(self, application_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM applications WHERE id = ?", (application_id,))
        return cursor.rowcount > 0

    @staticmethod
    def _validate(company: str, role: str, status: str) -> None:
        if not company.strip():
            raise StorageError("Company is required.")
        if not role.strip():
            raise StorageError("Role is required.")
        if status not in VALID_STATUSES:
            raise StorageError(f"Invalid status: {status}")

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> ApplicationRecord:
        return ApplicationRecord(
            id=int(row["id"]),
            company=str(row["company"]),
            role=str(row["role"]),
            status=str(row["status"]),  # type: ignore[arg-type]
            job_url=str(row["job_url"]),
            notes=str(row["notes"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )
