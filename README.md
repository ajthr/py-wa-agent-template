# AMD WhatsApp Bot

A dockerized **FastAPI** server.

## Quick Start

### Local (Poetry)

```bash
poetry install
cp .env.example .env
poetry run python -m app.main
```

### Docker

```bash
docker-compose up --build -d
```

### Verify

```bash
curl http://localhost:8000/health
# → {"status":"ok"}
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness probe |
