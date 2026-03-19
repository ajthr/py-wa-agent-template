# AMD WhatsApp Bot

A dockerized **FastAPI** server that responds to WhatsApp messages via the **Meta Cloud API**.

## Quick Start

```bash
# Install dependencies
poetry install

# Start dev environment (PostgreSQL, MinIO, Qdrant in Docker + app locally)
python run.py

# Or run everything in Docker
python run.py --runtime docker --build
```

### Run Script Options

| Command | What it does |
|---|---|
| `python run.py` | Dev + local (default) |
| `python run.py --runtime docker` | Dev, everything in Docker |
| `python run.py --env prod --runtime docker` | Production mode |
| `python run.py --logs` | **Also start Grafana/Loki/Promtail for logging** |
| `python run.py --down` | Stop all services |
| `python run.py --build` | Rebuild containers |

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness probe |
| `GET` | `/webhook` | Meta webhook verification |
| `POST` | `/webhook` | Incoming WhatsApp messages |

## Setup & Manuals

- **Environment config:** See [`.env.example`](.env.example) or copy `.env.dev` / `.env.prod`
- **Meta API setup:** See [`MANUAL_SETUP.md`](MANUAL_SETUP.md)
- **Log Management (Grafana):** See [`USER_MANUAL.md`](USER_MANUAL.md)
- **Project details:** See [`AGENT.md`](AGENT.md)
