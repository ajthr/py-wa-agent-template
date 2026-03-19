# AMD WhatsApp Bot

A dockerized **FastAPI** server that receives and responds to WhatsApp messages using the **Meta Cloud API**.

## Tech Stack

| Layer | Tool |
|---|---|
| Framework | FastAPI |
| HTTP Client | httpx (async) |
| Config | Pydantic Settings + `.env` |
| Database | PostgreSQL (dev: Docker) / SQLite fallback |
| Object Store | MinIO / S3 (dev: Docker) |
| Vector DB | Qdrant (dev: Docker) |
| Deps | Poetry |
| Runtime | Uvicorn |
| Container | Docker + Docker Compose |

## Project Structure

```
app/
├── main.py            # FastAPI entry point + lifespan
├── core/
│   ├── config.py      # Environment-based settings
│   └── database.py    # Async SQLAlchemy engine
├── models/
│   └── message.py     # Contact + Message tables
├── api/
│   └── webhook.py     # GET (verify) + POST (receive) webhook
└── services/
    ├── whatsapp.py    # Send messages via Meta Graph API
    ├── media.py       # Download + store media (local / S3)
    └── storage.py     # Persist messages to DB
```

## Quick Start

```bash
# Install dependencies
poetry install

# Start everything (infra in Docker + app locally)
python run.py

# Or run fully in Docker
python run.py --runtime docker --build
```

### Run Script

| Command | What it does |
|---|---|
| `python run.py` | Dev + local (default) |
| `python run.py --runtime docker` | Dev, everything in Docker |
| `python run.py --env prod --runtime docker` | Prod, everything in Docker |
| `python run.py --down` | Stop all services |
| `python run.py --build` | Rebuild containers |

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness probe |
| `GET` | `/webhook` | Meta webhook verification |
| `POST` | `/webhook` | Incoming WhatsApp messages |

## Environment Variables

See [`.env.example`](.env.example) for all variables and defaults.  
Env templates: [`.env.dev`](.env.dev) (Docker services) / [`.env.prod`](.env.prod) (managed services).

## Setup & Documentation

- **Meta API Setup:** See [`MANUAL_SETUP.md`](MANUAL_SETUP.md) for Meta Developer Account & WhatsApp API configuration.
- **Log Management:** See [`USER_MANUAL.md`](USER_MANUAL.md) for how to view isolated container logs using Grafana & Loki.

## Progress

- [x] Project scaffolding
- [x] FastAPI server with webhook endpoints
- [x] WhatsApp Cloud API integration (send message)
- [x] Docker + Docker Compose setup
- [x] Poetry for dependency management
- [x] Conversation storage (per-user isolation)
- [x] Image download and storage (local + S3/MinIO)
- [x] Dev/prod environment separation
- [x] Unified run script (`run.py`)
- [x] Documentation
