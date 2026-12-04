# API Reference — Development API

Open /docs on the FastAPI service for the live OpenAPI schema.

## Authentication
### POST /api/v1/auth/signup
Creates a user, workspace and owner membership.
```json
{"email":"owner@example.com","password":"use-a-unique-password-of-12-or-more","workspace_name":"Acme Voice"}
```
Returns access_token, token_type, user and workspace.

### POST /api/v1/auth/login
```json
{"email":"owner@example.com","password":"your-password"}
```
Returns a short-lived bearer token and the user's first workspace.

### GET /api/v1/auth/me
Requires Authorization: Bearer <access_token>.

## Workspace selection
Protected requests may include X-Workspace-ID. The server verifies membership before selecting it. Without the header, the token's default workspace is used.

## Agents
All agent routes require bearer authentication and workspace membership.
- GET /api/v1/agents — list agents in the selected workspace.
- POST /api/v1/agents — create an agent; owner/admin/member roles allowed.
- GET /api/v1/agents/{agent_id} — fetch only within the selected workspace.

Example create body:
```json
{"name":"Telugu Demo Agent","language":"te-IN","industry":"general"}
```
Supported languages: te-IN, hi-IN, en-IN.

## Status codes
200 success; 201 created; 401 missing/invalid authentication; 403 no membership; 404 resource not in selected workspace; 409 duplicate email; 422 validation error.

## Limitations
Email verification, password reset, MFA, refresh-token rotation, invitations, rate limiting, persistent audit events and production migrations are not implemented. Do not expose this API to real customers yet.
