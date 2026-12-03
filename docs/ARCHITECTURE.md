# AgentShield Architecture

## Architectural style
A modular monolith with one API process and explicit internal security boundaries. The security gateway is a separate logical enforcement component, not a separately deployed microservice.

## Logical components
1. Chat/API interface
2. Shared agent engine
3. Scoped knowledge retrieval
4. Typed tool registry and safe adapters
5. Independent security gateway
6. Output inspection and redaction
7. Human approval and reliability controls
8. Audit store and operator dashboard
9. Evaluation harness

## Request flow
User → API → trusted workflow/identity context → agent → scoped retrieval → proposed typed tool call → security gateway → ALLOW/BLOCK/REQUIRE_APPROVAL → bounded adapter → output inspection/redaction → grounded response → audit/operator view.

## Trust boundaries
- User input, retrieved documents and tool outputs are untrusted.
- Model-generated arguments are proposals, not authorization.
- Workflow, user identity and role must be resolved by trusted backend code.
- No agent-to-shell or agent-to-Python execution path.
- Protected actions fail closed if mandatory policy checks are unavailable.
- Audit events must redact sensitive values.

## Initial implementation
The current Phase 1 code implements FastAPI endpoints, a local allowlisted tool registry, argument validation, path traversal protection, a predefined demo DB read, deterministic agent demonstration and SQLite audit logging. The broader architecture is staged in the roadmap and should not be described as already implemented.

## Deployment view
Docker Compose is the primary MVP deployment. Kubernetes manifests are an optional local demonstration profile for Minikube/Kind. No cloud cluster or microservice mesh is required.
