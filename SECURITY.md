# Security Policy and Current Controls

## Reporting
Do not publish exploitable vulnerability details in public issues. Contact the repository owner privately with impact, affected endpoint/version and safe reproduction steps.

## Implemented in this development milestone
- Argon2 password hashing using pwdlib.
- Short-lived signed JWT access tokens with issuer, audience, issued-at and expiry validation.
- Membership checks for selected workspaces on protected requests.
- Workspace-scoped agent list/detail/create operations.
- Generic invalid-login response.
- Exact-origin CORS configuration hook.
- Baseline security response headers.
- Production startup guard against the development JWT secret and empty CORS allowlist.

## Production blockers
Email verification and recovery; MFA and refresh-token rotation/revocation; login/signup rate limiting and abuse monitoring; persistent audit trail; migrations and backup/restore validation; encryption-at-rest configuration; invitation lifecycle; CSP/HSTS; dependency scanning; formal privacy, retention, deletion and incident response.

## Deployment rules
- Generate AUTH_SECRET_KEY and store it in a secret manager; never commit it.
- Set ENVIRONMENT=production, a production database URL and explicit CORS_ORIGINS.
- Enforce HTTPS; restrict database network access and use least privilege.
- Do not store real health, payment or customer data in this development release.
