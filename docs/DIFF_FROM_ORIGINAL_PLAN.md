# Changes from the Initial Broad Plan

The initial concept risked becoming an oversized enterprise platform. The implementation has been narrowed to a student-buildable modular monolith with a clear gateway authorization path.

## Kept
- Customer and employee support as two distinct workflows.
- Shared deterministic agent engine and central security/governance gateway.
- Typed tools, role/workflow authorization, human approval queue and audit events.
- Self-hosted/local-first development.

## Implemented
- Phase 1 gateway foundation and typed tool validation.
- Phase 2 deterministic lexical retrieval with customer and employee knowledge collections.
- Phase 3 single-tool deterministic agent orchestration through the gateway.
- Phase 4 environment-backed demo bearer authentication and identity-derived workflow scope.
- Phase 5 employee synthetic service/VPN workflows and human-operated demo approval queue.
- Dockerfile and Docker Compose deployment profile; image/runtime verification must be recorded separately from source inspection.

## Deferred
- Embedding-based semantic retrieval and ingestion pipeline.
- Rich multi-tool/multi-step planning and external LLM integration.
- Enterprise identity provider, expiring/revocable credentials, MFA and tenant lifecycle.
- Output DLP, dashboard, evaluation harness, external approval integration and MCP.
- Kubernetes runtime validation on a target local cluster.

## Simplified
- Modular monolith instead of microservices.
- Docker Compose as the primary deployment path.
- Local Kubernetes as an optional later-stage demonstration.
- SQLite for initial audit and approval persistence.

## Verification status

Update test and deployment outcomes only from the latest actual execution. Do not copy historical test counts into this document without rerunning the complete suite.
