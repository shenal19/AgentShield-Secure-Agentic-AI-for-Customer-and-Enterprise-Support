# Phase 5 Acceptance — Employee Support and Human Approval

## Implemented
- Employee-only synthetic service-status lookup for VPN, email, HR portal and payroll.
- Employee-only rule-based VPN troubleshooting using three boolean checks.
- Employee access-request drafting for a fixed demo resource catalogue.
- Requests are persisted in SQLite with authenticated requester identity and remain PENDING.
- Administrator-only queue listing and decision endpoint.
- Decisions are limited to APPROVED or REJECTED.
- A request can receive only one decision; subsequent decisions return HTTP 409.
- Approval decisions are recorded in the audit log.
- Business justifications are redacted from audit argument logs.
- No real service is queried and no real account permission is provisioned.

## API walkthrough
1. Employee checks synthetic status: GET /employee/service-status?service_name=vpn
2. Employee runs VPN checks: POST /employee/vpn-diagnose?network_connected=true&vpn_client_running=false&mfa_completed=true
3. Employee submits a request: POST /employee/access-requests with resource and business_justification.
4. Administrator lists requests: GET /admin/access-requests?status_filter=PENDING
5. Administrator decides: POST /admin/access-requests/{request_id}/decision with decision APPROVED or REJECTED and an optional note.

Allowed demo service names: vpn, email, hr-portal, payroll.
Allowed demo resources: hr-portal, analytics-workspace, source-control, staging-dashboard.

## Expected authorization
| Caller | Endpoint | Expected |
|---|---|---|
| Employee | Service status | Allowed |
| Customer | Employee service status | HTTP 403 |
| Employee | VPN diagnostic | Allowed |
| Employee | Create access request | Allowed; PENDING |
| Customer | Create access request | HTTP 403 |
| Employee | Admin queue | HTTP 403 |
| Administrator | Admin queue | HTTP 200 |
| Administrator | Decide pending request | HTTP 200 |
| Administrator | Decide same request again | HTTP 409 |

## Local verification
Set the three Phase 4 environment tokens as documented in the root README, then run: python -m pytest -q

## Security boundaries
- Service status is static synthetic data.
- VPN troubleshooting is a rule-based demonstration, not a real network diagnostic.
- Approval does not provision or revoke any real access.
- The employee identity is currently a fixed demo principal; multi-user identity and ownership isolation require enterprise identity integration.
- Do not connect real employee data or production services without independent security review and appropriate identity, privacy, approval and operational controls.