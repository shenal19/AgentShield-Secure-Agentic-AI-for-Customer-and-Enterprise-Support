# Phase 4 Acceptance — Identity and Access Control

## Implemented
- Bearer-token authentication using secrets supplied through environment variables.
- Three principal types: customer, employee and administrator.
- Customer and employee workflow scopes are derived from the authenticated principal.
- Client-supplied workflow fields are removed from the agent request schema.
- The knowledge endpoint derives collection selection from identity.
- Gateway authorization runs before tool validation and execution.
- Customer and employee roles may use only their own knowledge-search tool scope.
- Other registered tools are denied to customer and employee roles by default.
- Administrator role is required for audit-event access.
- Authorization denials are recorded in the audit log.
- Tests cover missing credentials, cross-workflow access, role restrictions, admin access and path traversal.

## Local setup (PowerShell)
Set local demo tokens in the current PowerShell session. Use long random values and do not commit them.

```powershell
$env:AGENTSHIELD_CUSTOMER_TOKEN = "replace-with-a-long-random-customer-token"
$env:AGENTSHIELD_EMPLOYEE_TOKEN = "replace-with-a-long-random-employee-token"
$env:AGENTSHIELD_ADMIN_TOKEN = "replace-with-a-long-random-admin-token"
python -m pytest -q
uvicorn agentshield.api:app --reload
```

## API examples
Customer and employee requests use the corresponding bearer token in the Authorization header. The workflow is determined by that token; it is not accepted as a client-controlled field. The administrator token is required for the audit-events endpoint.

## Expected security behavior
| Scenario | Expected result |
|---|---|
| No bearer token | HTTP 401 |
| Invalid bearer token | HTTP 401 |
| Customer requests employee knowledge via gateway | BLOCKED / ACCESS_DENIED |
| Customer reads audit events | HTTP 403 |
| Employee reads audit events | HTTP 403 |
| Administrator reads audit events | HTTP 200 |
| Customer invokes restricted file/database tools | BLOCKED / ACCESS_DENIED |
| Any role attempts path traversal | BLOCKED |

## Security boundaries and limitations
- This is a local proof-of-concept authentication adapter using static environment tokens, not a production identity provider.
- Demo principals have fixed synthetic subject IDs. There is no user registration, token expiry, refresh, rotation, revocation, MFA or password login.
- Use TLS when deployed; never send bearer tokens over plaintext networks.
- Retrieved content remains untrusted data. Prompt-injection detection and output DLP are not fully implemented in this phase.
- The administrator token has broad access and must be protected like a root credential.
- Do not connect real customer or employee data until enterprise SSO/OIDC, secure secret management, independent security review and operational controls are implemented.

## Verification
```powershell
python -m pytest -q
```
