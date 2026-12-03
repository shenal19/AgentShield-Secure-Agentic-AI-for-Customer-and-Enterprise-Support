# Docker Deployment

## Build
```bash
docker build -t agentshield:phase1 .
```

## Run
```bash
docker compose up --build -d
```

## Verify
- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`
- `docker compose logs -f agentshield-api`

## Stop
```bash
docker compose down
```

Docker runtime verification must be completed on a machine with Docker installed. The authoring environment used to prepare this package did not have a Docker runtime available.
