.PHONY: install test run cli docker

install:
	python -m pip install --upgrade pip
	python -m pip install -r requirements.txt

test:
	pytest

run:
	uvicorn career_copilot.api:app --reload

cli:
	python -m career_copilot.cli analyze --resume data/sample_resume.txt --job data/sample_jobs.json --job-index 0

docker:
	docker compose up --build
