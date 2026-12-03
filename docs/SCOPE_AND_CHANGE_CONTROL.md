# Scope and Change Control

AgentShield is intentionally a modular monolith for a solo student build. Keep the security gateway independent as a logical boundary, but do not split the MVP into deployable microservices.

## Locked product scope
- Customer-facing and employee-facing support workflows.
- One shared agent engine.
- Separate knowledge collections, identity context and authorization scopes.
- Independent security gateway for typed tool validation, authorization and audit.
- Synthetic data and safe demo adapters only.

## Excluded from this proof of concept
- Real payments, refunds, account changes, production provisioning or irreversible actions.
- Direct LLM-to-shell or LLM-to-Python execution.
- Self-authorizing agents or policy bypasses.
- Production customer/employee data.
- Cloud Kubernetes, service mesh, multi-region and microservices.

## Change control
Add features only when they strengthen the core customer/employee agent-support story or demonstrably improve security, reliability, evaluation or usability. Every new tool needs a schema, permission rule, bounded execution path, tests and redacted audit event.
