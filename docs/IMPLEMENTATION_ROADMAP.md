# Implementation Roadmap (10–12 Weeks)

| Phase | Estimate | Deliverables |
|---|---:|---|
| 0. Foundation and design | Preparation | Requirements, threat model, synthetic data, scenarios |
| 1. Gateway foundation | Week 1 | FastAPI, validation, safe tools, deterministic agent path, redacted SQLite audit, tests, Docker configuration |
| 2. Knowledge base and RAG | Week 2 | Ingestion, chunking, deterministic lexical retrieval, source citations, separate customer/employee collections (implemented) |
| 3. Agentic reasoning/tool calling | Weeks 3–4 | Bounded agent orchestration, gateway-routed typed knowledge tool, execution trace, grounded answer and no-knowledge response (foundation implemented) |
| 4. Security/access control | Weeks 5–6 | Environment-backed demo bearer identity, customer/employee/admin roles, identity-derived workflow scopes, default-deny tool policy, admin-only audit endpoint, security tests (foundation implemented); enterprise IdP, token expiry/revocation, injection/output controls remain |
| 5. Employee workflow and approvals | Weeks 7–8 | Employee tools/knowledge, approval queue, step/time/call limits |
| 6. Dashboard/governance | Week 9 | Streamlit chat/operator dashboard, audit, denials, approvals, metrics |
| 7. Evaluation/deployment | Weeks 10–12 | Adversarial tests, benchmark report, Docker hardening, docs/demo; optional local Kubernetes |

## Minimum final demo
1. Customer receives a product answer grounded in an approved document.
2. Customer retrieves only their own synthetic order/service status.
3. Cross-user lookup is blocked.
4. Employee receives internal IT/policy answer from employee-only knowledge.
5. Malicious instructions in retrieved documents cannot bypass the gateway.
6. Access request is held for human approval.
7. Dashboard shows allowed/blocked calls, reasons, approvals and audit.
8. Docker Compose demo works; Kubernetes is an optional bonus.

## Working rules
Keep synthetic data only. Do not implement real payments, refunds, account provisioning or production writes. The gateway—not the model—owns authorization. Add a feature only with schema, policy, bounded adapter, tests and audit coverage.
