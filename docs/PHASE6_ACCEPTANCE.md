# Phase 6 Acceptance — Output Security and Governance Dashboard

## Delivered

- Deterministic output inspection for API/tool results and assembled agent answers.
- Redaction of common email, phone, bearer-token, API-key/password/secret assignment, and AWS access-key patterns.
- Non-blocking flags for selected prompt-injection-like phrases in generated/retrieved output. These flags recommend review; they do not prove malicious intent.
- Admin-only governance summary API at `GET /admin/governance/summary`.
- Read-only browser dashboard at `GET /dashboard`; an administrator enters the demo bearer token and the page requests metrics using the protected endpoint.
- Aggregated allowed/blocked counts, reason-code counts, tool counts, approval-state counts, and a limited recent-event view.
- Tests for redaction, recursive inspection, review flags, admin authorization, summary minimization, and dashboard loading.

## How to use

1. Start AgentShield using the local Python or Docker Compose instructions.
2. Open `http://127.0.0.1:8000/dashboard`.
3. Enter the administrator demo bearer token configured privately in the environment.
4. Select **Load governance metrics**.

The dashboard is read-only. It does not approve requests or modify policies.

## API

- `GET /admin/governance/summary` — administrator-only aggregated metrics.
- `GET /events` — administrator-only audit event list.
- `GET /dashboard` — static dashboard page; it contains no private metrics until the protected API request succeeds.

The summary counts are bounded to the most recent 500 audit events and 200 synthetic approval requests.

## Limitations

- Pattern-based DLP is not comprehensive and can produce false positives or miss sensitive data.
- Prompt-injection phrase flags are heuristic review signals, not a semantic security classifier.
- The audit store is a local SQLite database; it is not tamper-evident or centrally monitored.
- Demo bearer tokens are static environment credentials, not enterprise identity.
- This remains a student proof of concept and is not production-certified security software.
