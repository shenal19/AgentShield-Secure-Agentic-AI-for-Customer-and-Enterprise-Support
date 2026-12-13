# AgentShield

**AgentShield: Secure Agentic AI for Customer and Enterprise Support**

A self-hosted agentic AI support proof of concept for customer-facing and internal employee support, using one shared agent engine and an independent security/governance gateway.

## Current implementation

Phases 1–6 provide a deterministic FastAPI modular monolith, customer/employee scoped local knowledge retrieval, a bounded single-tool agent flow, environment-configured demo bearer identities, synthetic employee IT workflows, a SQLite approval queue, audit events, deterministic output redaction, and an admin-only governance dashboard. Approvals are demonstrative only and never provision real access. This is a student proof of concept, not production-certified security software.

Evaluation harness, enterprise identity integration, expiring/revocable credentials, richer multi-step planning, and MCP integration remain future work. Phase 6 output inspection uses pattern matching and is not comprehensive DLP.

## Requirements

- Python 3.11+
- Docker Engine with Docker Compose v2 (recommended deployment path)
- No paid API or external model is required for the deterministic demo

## Local Python development (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:AGENTSHIELD_CUSTOMER_TOKEN = "replace-with-a-long-random-customer-token"
$env:AGENTSHIELD_EMPLOYEE_TOKEN = "replace-with-a-long-random-employee-token"
$env:AGENTSHIELD_ADMIN_TOKEN = "replace-with-a-long-random-admin-token"
python -m pytest -v
uvicorn agentshield.api:app --reload
```

API docs: http://127.0.0.1:8000/docs  \nGovernance dashboard: http://127.0.0.1:8000/dashboard (admin token required to load metrics)

## Docker Compose deployment

1. Copy the example environment file and replace every placeholder with a long random local demo token:

   ```bash
   cp .env.example .env
   ```

   In PowerShell use `Copy-Item .env.example .env`. Never commit `.env`.

2. Build and start the service:

   ```bash
   docker compose up --build -d
   ```

3. Check health and logs:

   ```bash
   docker compose ps
   docker compose logs -f agentshield-api
   curl http://127.0.0.1:8000/health
   ```

4. Open http://127.0.0.1:8000/docs. Use a token from the private `.env` file as a Bearer token for protected endpoints.

5. Stop the app while retaining its named runtime volume:

   ```bash
   docker compose down
   ```

   To also delete the demo database volume, use `docker compose down -v` (destructive).

The container runs as UID 10001, uses a read-only root filesystem, drops Linux capabilities, binds only to localhost, and persists SQLite state in the named `agentshield-runtime` volume. Customer and employee knowledge documents are copied into the image.

## Troubleshooting Docker

- Ensure Docker Desktop is running and its WSL 2 engine is enabled on Windows.
- Check `docker info` and `docker compose version` before starting.
- Compose reads credentials from a private local `.env` file created from `.env.example`.
- If port 8000 is occupied, stop the conflicting process before starting AgentShield.

## Optional Kubernetes

See `deployment/kubernetes/README.md`. Kubernetes is a later optional deployment profile, not required for local development.

## Security boundary

These bearer tokens are demonstration credentials, not enterprise identity. Do not connect real customer data, employee records, production services, or privileged systems. A production deployment requires independent security review, identity-provider integration, managed secrets, hardened audit integrity and retention, monitoring, backup/recovery, vulnerability management, and privacy/legal review.
