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
The repository contains Phase 1 gateway foundations, Phase 2 deterministic retrieval, Phase 3 bounded agent orchestration, a Phase 4 access-control foundation, and Phase 5 employee workflows with a synthetic human-approval queue. Phase 4 adds environment-configured bearer tokens, customer/employee/admin principals, identity-derived workflow scope, default-deny tool authorization, admin-only audit access, and security tests. Phase 5 adds employee-only synthetic service status, rule-based VPN troubleshooting, access-request drafting, and an administrator approval queue with one-time decisions. These demo approvals never provision real access.

Embedding-based semantic retrieval, richer multi-tool planning, enterprise identity-provider integration, expiring/revocable credentials, external approval integrations, output DLP, dashboard, evaluation harness and MCP are later phases. Kubernetes manifests are an optional final-stage local deployment profile and are not runtime-tested.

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
$env:AGENTSHIELD_CUSTOMER_TOKEN = "replace-with-a-long-random-customer-token"
$env:AGENTSHIELD_EMPLOYEE_TOKEN = "replace-with-a-long-random-employee-token"
$env:AGENTSHIELD_ADMIN_TOKEN = "replace-with-a-long-random-admin-token"
python -m pytest -q
```

Run API:
```powershell
uvicorn agentshield.api:app --reload
```
Open `http://127.0.0.1:8000/docs`. Use a bearer token in the Authorization header. Employee workflow endpoints are `GET /employee/service-status`, `POST /employee/vpn-diagnose`, and `POST /employee/access-requests`. Administrators use `GET /admin/access-requests` and `POST /admin/access-requests/{request_id}/decision`.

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
- `docs/PHASE4_ACCEPTANCE.md`
- `docs/PHASE5_ACCEPTANCE.md`
- `docs/DIFF_FROM_ORIGINAL_PLAN.md`
- `docs/DOCKER_DEPLOYMENT.md`
- `docs/assets/agentshield_architecture_overview.png`

## Product boundary
This is a student proof of concept and potential controlled-pilot candidate, not certified production security software. Before connecting real company systems/data, independent security review, enterprise identity integration, secrets management, privacy/legal review, hardened audit, dependency/vulnerability checks, load/recovery testing and operational processes are required.
