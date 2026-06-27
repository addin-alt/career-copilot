"""Command-line interface for Career Copilot."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .analyzer import analyze_match
from .models import ApplicationRecord
from .storage import ApplicationStore


def _read_text_file(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def _read_job_description(path: str, job_index: int) -> str:
    raw = Path(path).read_text(encoding="utf-8")
    if path.endswith(".json"):
        data = json.loads(raw)
        if isinstance(data, list):
            try:
                job = data[job_index]
            except IndexError as exc:
                raise SystemExit(f"No job exists at index {job_index}.") from exc
            if isinstance(job, dict):
                return str(job.get("description", ""))
        if isinstance(data, dict):
            return str(data.get("description", raw))
    return raw


def analyze_command(args: argparse.Namespace) -> None:
    resume_text = _read_text_file(args.resume)
    job_description = _read_job_description(args.job, args.job_index)
    report = analyze_match(resume_text, job_description)
    print(json.dumps(report.to_dict(), indent=2))


def add_application_command(args: argparse.Namespace) -> None:
    store = ApplicationStore(args.db)
    record = store.create(
        ApplicationRecord(
            company=args.company,
            role=args.role,
            status=args.status,
            job_url=args.job_url,
            notes=args.notes,
        )
    )
    print(json.dumps(record.__dict__, indent=2))


def list_applications_command(args: argparse.Namespace) -> None:
    store = ApplicationStore(args.db)
    records = store.list(status=args.status)
    print(json.dumps([record.__dict__ for record in records], indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="career-copilot",
        description="Analyze resume/job fit and track software-engineering applications.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="Compare a resume with a job description.")
    analyze_parser.add_argument("--resume", required=True, help="Path to a plain-text resume file.")
    analyze_parser.add_argument("--job", required=True, help="Path to a job description text or JSON file.")
    analyze_parser.add_argument("--job-index", type=int, default=0, help="Index when --job points to a JSON list.")
    analyze_parser.set_defaults(func=analyze_command)

    add_parser = subparsers.add_parser("add", help="Add an application to the tracker.")
    add_parser.add_argument("--db", default="career_copilot.db", help="SQLite database path.")
    add_parser.add_argument("--company", required=True)
    add_parser.add_argument("--role", required=True)
    add_parser.add_argument("--status", default="saved")
    add_parser.add_argument("--job-url", default="")
    add_parser.add_argument("--notes", default="")
    add_parser.set_defaults(func=add_application_command)

    list_parser = subparsers.add_parser("list", help="List tracked applications.")
    list_parser.add_argument("--db", default="career_copilot.db", help="SQLite database path.")
    list_parser.add_argument("--status", default=None)
    list_parser.set_defaults(func=list_applications_command)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
