# Threat Model — Identity and Workspace Isolation

## Assets
User credentials, access tokens, workspace membership, agent configuration and system prompts.

## Trust boundaries
Browser ↔ API; API ↔ database; authenticated user ↔ selected workspace; future voice/integration providers ↔ platform.

## Threats and mitigations
| Threat | Current mitigation | Remaining work |
|---|---|---|
| Password disclosure | Argon2 hashing | Breached-password checks and recovery hardening |
| Forged/expired token | Fixed HS256, signature, issuer, audience and expiry checks | Key rotation, revocation and refresh tokens |
| Unauthenticated API use | Bearer auth on agent routes | Rate limiting and abuse detection |
| Cross-tenant IDOR/BOLA | Membership verification and workspace-scoped agent queries | Broader resource-coverage tests |
| Role escalation | Write dependency checks owner/admin/member | Role management and audit |
| Credential stuffing | Generic invalid-login response | Throttling, alerting and MFA |
| Browser misconfiguration | Exact CORS origins and security headers | CSP/HSTS and deployment review |
| Secret leakage | Environment signing key and production startup guard | Secret scanning and managed secret storage |

## Assumptions
TLS is terminated by a trusted deployment edge. Database credentials and JWT signing secrets are controlled by the operator. Workspace IDs are identifiers, never authorization credentials. Every new tenant-owned table and endpoint must enforce workspace membership.

## Release gate
No real customer onboarding or PSTN calls until authentication, authorization, isolation, abuse controls, migrations, logging, backup/restore, privacy and penetration testing pass.
