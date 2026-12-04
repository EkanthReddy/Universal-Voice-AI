# Universal Voice AI — Development Workspace

This repository is being developed in milestones. The current release adds account signup/login, workspace membership and workspace-scoped agent APIs. It is not yet a production voice-calling service.

## Run in GitHub Codespaces

### 1. Backend API
Open a terminal:

```bash
cd /workspaces/Universal-Voice-AI/dev/backend
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open the forwarded port 8000 and visit `/docs` for the API explorer.

### 2. Frontend dashboard
Open a second terminal using the plus icon in the Terminal panel:

```bash
cd /workspaces/Universal-Voice-AI/dev/frontend
npm install
npm run dev -- --host 0.0.0.0
```

Open forwarded port 5173. Create an account with a unique email and a password of at least 12 characters. Signup creates a workspace and makes the first user its owner.

### 3. Verify the backend
In a terminal with the backend virtual environment active:

```bash
cd /workspaces/Universal-Voice-AI/dev/backend
PYTHONPATH=. pytest -q
```

Build the frontend:

```bash
cd /workspaces/Universal-Voice-AI/dev/frontend
npm run build
```

## Authentication and workspace API

- `POST /api/v1/auth/signup` creates a user, workspace and owner membership.
- `POST /api/v1/auth/login` returns a short-lived bearer token.
- `GET /api/v1/auth/me` returns the authenticated user and workspace.
- Agent endpoints require `Authorization: Bearer <token>`.
- Optional `X-Workspace-ID` selects another workspace only after membership verification.
- All agent list/detail/create queries are scoped to the verified workspace.

## Environment configuration

Copy `backend/.env.example` to `backend/.env` for local overrides. The development signing key is for local development only. Before deployment, set a unique secret of at least 32 characters through the hosting platform's secret manager, set `ENVIRONMENT=production`, and configure exact `CORS_ORIGINS`.

## Current working features

- Signup and login UI.
- Argon2 password hashing and signed short-lived JWT access tokens.
- User, workspace and membership database models.
- Workspace membership verification and role-gated agent creation.
- Workspace-scoped agent list and detail endpoints.
- Telugu, Hindi and Indian English agent configuration.
- Baseline security response headers and CORS allowlist configuration.
- Automated backend tests for authentication and cross-workspace isolation.

## Not production-ready

The following remain release blockers: email verification, password recovery, MFA, refresh-token rotation/revocation, login/signup rate limiting, persistent audit logs, invitation and role-management workflows, database migrations, secret scanning, full CSP/HSTS deployment configuration, backup/restore validation, comprehensive SAST/DAST and independent security review.

The frontend currently uses session storage for its short-lived access token. This is a development implementation; production session architecture requires a separate security review.

Live PSTN calling, provider credentials, real customer data and health/patient data are deliberately out of scope until the security release gates are completed. Do not expose this development API publicly with real data.
