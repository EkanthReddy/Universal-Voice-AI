# Universal Voice AI — Product Requirements

## Product vision
A multi-tenant SaaS platform for creating, testing, deploying and managing multilingual AI voice agents. Initial supported languages: Telugu (te-IN), Hindi (hi-IN) and Indian English (en-IN).

## Current milestone: identity and workspace security
Every protected API request must be authenticated, every workspace resource must be scoped to a verified membership, and write operations must enforce workspace roles.

### Users and workspaces
- Signup creates a user, workspace and owner membership.
- Users authenticate to obtain a short-lived signed bearer access token.
- Membership is verified on every protected request.
- X-Workspace-ID selects a workspace only after membership verification.

### Authorization
- owner/admin/member may create agent configurations.
- viewer may read but may not create or modify.
- Every tenant-owned query must include the verified workspace identifier.
- Cross-workspace resource access returns 404.

### Security requirements
- Argon2 password hashing via pwdlib.
- Signed HS256 JWT with issuer, audience, issued-at and expiry validation.
- Exact CORS allowlist in deployed environments.
- Baseline response security headers.
- Production startup refuses the development signing secret and empty CORS configuration.
- Never commit secrets or real customer/patient data.

## Product roadmap
1. Identity, workspace membership and authorization.
2. Agent studio and configuration lifecycle.
3. Browser-based audio conversation testing.
4. Streaming STT → LLM → TTS with interruption handling.
5. Approved telephony provider adapters and inbound/outbound call controls.
6. Contacts, campaigns, consent/suppression and scheduling.
7. Call transcripts, summaries, outcomes and usage analytics.
8. Billing, integrations, webhooks and MCP tool gateway.

## Out of scope for this milestone
Live PSTN calling, real customer/patient data, payment processing, password reset, email verification, MFA and refresh-token rotation.

## Acceptance criteria
- Unauthenticated agent API requests receive 401.
- Invalid credentials receive a generic 401; duplicate signup receives 409.
- A new owner can create and read agents.
- A different workspace cannot list or fetch another workspace's agents.
- Unsupported languages are rejected.
- Frontend signup/login attaches bearer tokens to protected API calls.
- Backend tests and frontend production build pass before this milestone is complete.
