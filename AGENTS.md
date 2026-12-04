# Agent Instructions

## Project rules
- Work on the development branch; never push directly to main.
- Read relevant code and tests before editing.
- Keep changes small, typed, reviewable and covered by tests.
- Never commit secrets, tokens, customer data, patient data, recordings or real call transcripts.
- Do not enable real telephony or production customer data until security release gates are met.

## Backend
- Python + FastAPI + SQLAlchemy + Pydantic.
- All protected resource access must derive user and workspace from verified authentication and membership.
- Never accept a tenant/workspace ID from a request body as proof of authorization.
- Every tenant-owned query must include the verified workspace scope.
- Add tests for unauthenticated access, role checks and cross-workspace access.
- Use database migrations for deployed schema evolution; do not rely on create_all in production.

## Frontend
- React + TypeScript + Vite.
- Never place provider secrets in browser code.
- Handle expired sessions and API errors safely.
- Avoid rendering untrusted HTML or logging credentials.

## Security review checklist
Authentication and authorization; workspace isolation and IDOR/BOLA tests; password hashing and token validation; CORS, security headers, rate limits and brute-force protection; CSRF review for cookie sessions; secret management; audit events; retention/deletion; backup controls; dependency and static analysis scans.

## Commands
- Backend tests: cd dev/backend && pip install -r requirements.txt && PYTHONPATH=. pytest -q
- Backend server: cd dev/backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
- Frontend build: cd dev/frontend && npm ci && npm run build
