# Development roadmap

1. **API foundation (current):** health endpoint, agent configuration API, language selection, persistence and tests.
2. **Identity and tenancy:** organizations, users, authentication, roles, tenant isolation tests and audit events.
3. **Agent Studio:** React/TypeScript UI for agent creation, prompts, knowledge and workflows.
4. **Browser voice MVP:** microphone streaming, speech recognition, LLM and speech synthesis adapters; Telugu, Hindi and English round-trip; interruption handling and transcripts.
5. **Commercial features:** usage metering, quotas, billing ledger, human handoff, CRM and webhooks.
6. **Telephony:** approved provider integration, consent and do-not-call controls, quiet hours, webhook verification and call recording retention.

## Safety and release gates

- No outbound calls before consent and suppression checks.
- Do not use real patient data without formal authorization and appropriate safeguards.
- Healthcare agents handle administrative workflows only; clinical questions transfer to authorized staff.
- No production multi-tenant deployment until authentication and tenant isolation are implemented and tested.
