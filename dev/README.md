# Universal Voice AI — Development

Provider-neutral, multilingual voice-agent platform. This repository is being built incrementally; this first milestone establishes a runnable API foundation.

## Run locally

Requires Python 3.11+.

```bash
cd dev/backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs.

## First milestone

- FastAPI service and health check
- Agent configuration create/list/read endpoints
- Telugu (te-IN), Hindi (hi-IN), English (en-IN) configuration
- SQLite for zero-setup local development; PostgreSQL-ready configuration
- Automated API tests

This milestone does not yet make phone calls or invoke paid STT/LLM/TTS services. Browser voice and provider adapters are the next milestone. Never place provider secrets in source code.
