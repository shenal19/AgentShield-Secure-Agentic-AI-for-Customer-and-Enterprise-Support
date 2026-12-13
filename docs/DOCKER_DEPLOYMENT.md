# Docker Deployment

Docker Compose is the intended local deployment path for AgentShield.

## Prerequisites

- Docker Desktop with WSL 2 backend on Windows, or Docker Engine on Linux.
- Docker Compose v2.
- A working Docker daemon (`docker info`).

## Configure local demo credentials

PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Edit `.env` and replace all three placeholder values with unique, long random demo tokens. Keep `.env` private; it is gitignored and excluded from the build context. These are proof-of-concept credentials, not production identity.

## Build and start

```bash
docker compose config
docker compose up --build -d
docker compose ps
```

## Verify

```bash
docker compose logs --tail=100 agentshield-api
curl http://127.0.0.1:8000/health
```

Open:

- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/docs

For protected endpoints, send a token from your private `.env` file as a Bearer token. Test both customer and employee scoped knowledge using `POST /agent/run`.

## Persistence and shutdown

The named `agentshield-runtime` volume stores SQLite audit and approval data across container recreation.

```bash
docker compose down
```

To delete the demo database volume as well:

```bash
docker compose down -v
```

The second command is destructive to local demo state.

## Security configuration

The image runs as a non-root user. Compose retains a read-only root filesystem, writable runtime volume, temporary filesystem for `/tmp`, dropped Linux capabilities, no-new-privileges, and localhost-only port binding.

This remains a student proof of concept. Do not use real customer or employee data or treat static bearer tokens as enterprise identity.

## Troubleshooting

- If `docker info` cannot connect, start Docker Desktop and verify its WSL 2 backend.
- If Compose reports a missing `.env`, create it from `.env.example`.
- If port 8000 is occupied, stop the other process or change the host-side port mapping.
- Inspect logs using `docker compose logs -f agentshield-api`.
