# AgentShield

**AgentShield: Secure Agentic AI for Customer and Enterprise Support**

A self-hosted Agentic AI support application for two workflows—customer-facing support and internal employee support—using one shared agent engine and an independent security/governance gateway.

## Product promise
Automate useful support tasks while controlling what agents can access, which tools they can invoke, what data they can return and which actions require human approval.

## Two workflows, one platform
- Customer support: product/service questions, approved troubleshooting, synthetic order/service lookups, response drafts and human escalation.
- Employee support: internal policy and IT knowledge, onboarding, simulated service checks, troubleshooting and access-request drafts.

Both workflows have separate knowledge scopes, user context and permissions, but share the same agent engine and security gateway.

## Security is central
Every protected tool call must pass through the gateway. The agent cannot authorize itself or bypass policy. The gateway validates identity, role, tool, arguments and resource scope; applies default-deny rules; requires approval for configured sensitive actions; inspects outputs; enforces execution limits; and records redacted audit events.

## Current implementation status
The repository contains the Phase 1 FastAPI gateway foundation, Phase 2 deterministic knowledge retrieval, and Phase 3 bounded agent orchestration. The agent selects the scoped knowledge-search tool, routes it through the security gateway, records an execution trace, and returns source-cited excerpts. Customer and employee collections remain separate. Phase 1 also includes controlled local tools, request validation, SQLite audit logging with redaction, automated tests, Dockerfile and Docker Compose configuration.

Embedding-based semantic retrieval, richer multi-tool planning, full trusted identity and scoped authorization, approval workflow, output DLP, dashboard, evaluation harness and MCP are later phases. Kubernetes manifests are an optional final-stage local deployment profile and are not runtime-tested.

## Deployment plan
- Required: Docker image + Docker Compose.
- Optional: local Kubernetes using Minikube or Kind.
- Keep one modular application; no microservices or paid cloud services required.

## Technology direction
Python 3.11+, FastAPI, Pydantic, Streamlit, SQLite, pytest, Docker, Docker Compose; one local retrieval store and optional local LLM. Tests must have a deterministic path without paid APIs.

## Setup (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m pytest -q
```

Run API:
```powershell
uvicorn agentshield.api:app --reload
```
Open `http://127.0.0.1:8000/docs`. Try `POST /agent/run` with `{\"task_id\":\"demo-1\",\"workflow\":\"customer\",\"message\":\"How do I reset my password?\"}`.

## Docker
```bash
docker compose up --build -d
```
Verify `http://127.0.0.1:8000/health`. Logs: `docker compose logs -f agentshield-api`. Stop: `docker compose down`.

## Kubernetes (optional final phase)
See `deployment/kubernetes/README.md`. Use Minikube or Kind; load the locally built image before applying manifests.

## Documentation
- `docs/PROJECT_SPECIFICATION.md`
- `docs/ARCHITECTURE.md`
- `docs/IMPLEMENTATION_ROADMAP.md`
- `docs/PHASE1_ACCEPTANCE.md`
- `docs/PHASE2_ACCEPTANCE.md`
- `docs/PHASE3_ACCEPTANCE.md`
- `docs/DIFF_FROM_ORIGINAL_PLAN.md`
- `docs/DOCKER_DEPLOYMENT.md`
- `docs/assets/agentshield_architecture_overview.png`

## Product boundary
This is a student proof of concept and potential controlled-pilot candidate, not certified production security software. Before connecting real company systems/data, independent security review, enterprise identity integration, secrets management, privacy/legal review, hardened audit, dependency/vulnerability checks, load/recovery testing and operational processes are required.
