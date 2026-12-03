# AgentShield: Secure Agentic AI for Customer and Enterprise Support

## 1. Executive summary
AgentShield is a self-hosted Agentic AI support platform combining customer-facing and internal employee assistance with secure tool execution, access control, human approvals, audit logging and AI governance. It is a student proof of concept designed to demonstrate a controlled agent workflow, not a certified production security product.

## 2. Problem
Support agents need to retrieve knowledge and perform bounded tasks, but tool-using AI can expose data, cross user boundaries, follow malicious retrieved instructions or execute actions without adequate oversight. A support assistant therefore needs a policy enforcement layer independent of the model.

## 3. Product goals
- Support customers with product/service knowledge, safe troubleshooting, synthetic lookups, response drafts and human escalation.
- Support employees with internal policies, onboarding, IT troubleshooting, simulated service checks and access-request drafts.
- Reuse one agent engine while isolating workflow knowledge, identity and authorization.
- Enforce tool permissions and resource scope outside the LLM.
- Require human approval for configured sensitive actions.
- Record redacted audit events and provide operator visibility.
- Evaluate benign task completion and resistance to misuse.

## 4. Non-goals
- Real refunds, payments, account writes, production provisioning or irreversible actions.
- Direct LLM-to-shell/Python execution.
- Agent self-authorization or model-controlled policy overrides.
- Production deployment or certification claims.
- A microservices architecture.

## 5. Logical architecture
1. Chat/API interface
2. Shared agent engine
3. Scoped knowledge retrieval
4. Typed tool registry and safe adapters
5. Independent security gateway
6. Output inspection and redaction
7. Human approval and reliability controls
8. Audit store and operator dashboard
9. Evaluation harness

## 6. Request lifecycle
1. User submits a request through chat/API.
2. Backend resolves trusted workflow and identity context.
3. Agent retrieves only from the matching permitted knowledge scope.
4. Agent proposes a registered typed tool call when needed.
5. Gateway validates tool, schema, identity, role and resource scope.
6. Policy returns ALLOW, BLOCK or REQUIRE_APPROVAL.
7. Only allowed/approved calls execute through bounded safe adapters.
8. Output inspection checks untrusted-content indicators and sensitive data; redacts as configured.
9. Agent generates a grounded response.
10. Redacted audit events are stored and made visible to operators.

## 7. Policy precedence
- Unknown tool, invalid schema or invalid identity: BLOCK.
- Cross-user, cross-workflow or out-of-scope resource: BLOCK.
- Explicit policy deny: BLOCK regardless of agent output or ML score.
- Configured sensitive action: REQUIRE_APPROVAL.
- ALLOW only after all mandatory checks pass.
- Any future ML score is advisory only and cannot grant authorization or override a deny.
- Fail closed for protected operations if required checks are unavailable.
- Retrieved documents and tool outputs are untrusted data; they cannot modify policy.
- Identity/workflow context must come from trusted backend code, not free-form model output.
- No direct LLM-to-Python execution; agent proposes typed calls, gateway validates and invokes.

## 8. Initial safe tools (planned)
Customer: `search_product_docs`, `lookup_demo_order_status`, `draft_customer_response`, `escalate_to_human`.

Employee: `search_internal_policies`, `check_demo_service_status`, `diagnose_demo_vpn`, `draft_access_request`.

All adapters use synthetic data. Drafts/escalations create reviewable records only. They do not issue real refunds, payments, account changes or provisioning.

## 9. Technology and delivery
Python 3.11+, FastAPI, Pydantic, SQLite, pytest, Docker and Docker Compose. Streamlit dashboard, one local retrieval store and optional local LLM are later increments. Kubernetes on Minikube/Kind is an optional final-stage demo, not a prerequisite.

## 10. MVP acceptance scenarios
- Customer answer grounded in an approved product document.
- Customer can read only their own synthetic order/service record.
- Cross-user lookup is blocked.
- Employee answer comes only from employee knowledge.
- A malicious retrieved instruction cannot bypass the gateway.
- Access request is held for approval.
- Operator view shows decisions, reasons, approval states and audit.
- Docker Compose starts and health endpoint responds.

## 11. Evaluation
Measure benign task completion, unauthorized execution/attack success, prevention rate, false positives, cross-scope attempts blocked, approval outcomes, loop prevention and p50/p95 gateway overhead. Never fabricate scores; document datasets, scenarios and test results.
