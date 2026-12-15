# Phase 7 Acceptance — Agent-to-Resource Security Gateway (M4)

## Scope
The resource gateway is a separate enforcement point between the agent runtime and resource connectors. The proof of concept uses synthetic in-process connectors only; it does not make arbitrary outbound HTTP requests.

## Implemented controls
- Exact host + path allowlists per workflow (customer and employee).
- HTTPS-only destination validation; reject IP literals, localhost/unqualified hosts, userinfo, fragments, non-standard ports, URL query strings and non-canonical paths.
- Bounded query object with string-only values.
- Outbound inspection before connector invocation; sensitive-pattern findings and selected injection markers block the request.
- Inbound response inspection; sensitive patterns are redacted and selected instruction-like risk markers cause response withholding.
- Resource content is explicitly labelled untrusted reference data.
- Audit records retain destination host/path, query key names and inspection categories only; never query values or response bodies.
- Admin identity is not treated as a customer or employee resource identity.

## Synthetic connector grants
| Workflow | Host | Path |
|---|---|---|
| Customer | support.demo.local | /returns |
| Customer | catalog.demo.local | /products |
| Employee | intranet.demo.local | /policies |
| Employee | it-services.demo.local | /status |

## Out of scope
- Arbitrary public website crawling or generic URL fetch.
- Live enterprise APIs, SSO, OAuth, service accounts or real system changes.
- Production-grade DNS pinning/rebinding prevention, egress firewall, redirect policy, TLS certificate policy, request/response size and timeout controls, and secrets management.
- Semantic prompt-injection detection. Current inspection is deterministic pattern matching.

## Acceptance checks
1. Correct workflow can reach its synthetic fixture.
2. Cross-workflow and unknown destinations are denied.
3. Unsafe URL forms are denied.
4. Sensitive outbound data is blocked before connector invocation.
5. Suspicious inbound instruction-like content is withheld (covered by the resource-gateway unit boundary).
6. Audit records do not retain query values or response bodies.
