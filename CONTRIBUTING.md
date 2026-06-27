# Contributing

Thanks for improving Career Copilot.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```

## Development guidelines

- Keep analyzer behavior deterministic unless a new test clearly documents the change.
- Add tests for any scoring or storage behavior changes.
- Keep external dependencies minimal.
- Prefer clear, explainable scoring over opaque ranking.
- Update README examples when public commands or endpoints change.
