# Changes from the Initial Broad Plan

The initial concept risked becoming an oversized enterprise platform. The implementation has been narrowed to a student-buildable modular monolith with a strong independent gateway boundary.

## Kept
- Customer and employee support as two distinct workflows.
- Shared agent engine and central security/governance gateway.
- Typed tools, least privilege, human approval, audit and evaluation.
- Self-hosted/local-first development.

## Deferred
- RAG ingestion/retrieval and scoped knowledge collections.
- Customer/employee identity and resource-level authorization.
- Approval queue and output inspection/redaction beyond audit-key redaction.
- Streamlit operator dashboard and evaluation harness.
- Local LLM and MCP integration.

## Simplified
- Modular monolith instead of microservices.
- Docker Compose as required deployment path.
- Local Kubernetes as optional stretch demonstration.
- SQLite for initial audit persistence.

## Current implementation truth
Phase 1 source, tests and deployment configuration are present. The latest recorded automated test result is 8 passed. Docker, Compose and Kubernetes runtime behavior have not been verified in the authoring environment.
