# Universal Voice AI — runnable development application

This workspace contains the first runnable full-stack milestone: a React dashboard, FastAPI agent API, and PostgreSQL persistence. The browser UI and API are served together by Docker Compose.

## Run the application

Install Docker Desktop, then from this directory run:

```bash
docker compose up --build
```

Open **http://localhost:8080**. API health is available at **http://localhost:8080/health** and API docs at **http://localhost:8080/api/docs** only if the API docs path is accessed directly on the API service; for local development use http://localhost:8000/docs.

Stop the services with:

```bash
docker compose down
```

Data persists in the `voiceai_postgres` Docker volume. To reset local development data, run `docker compose down -v` (this permanently deletes that local database volume).

## Run without Docker

Terminal 1 — API:

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Terminal 2 — dashboard:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies API requests to http://localhost:8000.

## Working features

- Dashboard loads persisted agent configurations from the API.
- Create an agent with name, description, language, industry template and system instructions.
- Search and filter the agent list.
- Telugu (`te-IN`), Hindi (`hi-IN`) and Indian English (`en-IN`) agent configuration.
- PostgreSQL persistence in Compose; SQLite fallback for quick API development.
- CI runs backend tests and a frontend production build.

## Current limitations — not production-ready

The dashboard is a working agent-configuration application, not yet a live voice-calling product. Call counts, usage, contacts, billing and phone integration are placeholders. Browser microphone streaming and STT/LLM/TTS are the next milestone.

Authentication, real organization membership, tenant isolation, audit logging, rate limiting, secret management and production migrations must be implemented and security-tested before exposing this service to multiple customers or real personal/health data. The current API uses one hard-coded development tenant and must not be deployed as a public multi-tenant service. Do not put provider keys or real customer/patient data in this repository.
