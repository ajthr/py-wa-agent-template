# Commit Log

> **How to view diffs locally:**
>
> ```bash
> # View a specific commit's diff
> git show <hash>
>
> # Compare two commits
> git diff <hash1>..<hash2>
>
> # Compare branches
> git diff main..develop
> ```
>
> Once a GitHub/GitLab remote is added, each commit section below
> includes URL templates you can use. Replace `OWNER/REPO` with
> your repository path.

---

## Branch: `main`

### `007f777` — Add FastAPI skeleton with Docker and Poetry

**Date:** 2026-03-20 00:38 IST

Initialised the project with a minimal FastAPI app, Docker setup,
and Poetry for dependency management.

**What's in this commit:**

- FastAPI app with a `/health` liveness endpoint
- `Dockerfile` (Python 3.12-slim) and `docker-compose.yml`
- `pyproject.toml` + `poetry.lock` — Poetry-managed deps
- `.gitignore` and `.dockerignore`
- `README.md`

**View diff:**

```bash
git show 007f777
```

<!-- GitHub: https://github.com/OWNER/REPO/commit/007f777 -->

---

## Branch: `develop` (branched from `main`)

### `ebeaee1` — Add WhatsApp webhook and Cloud API integration

**Date:** 2026-03-20 01:33 IST  
**Parent:** `007f777`

Added the full WhatsApp Cloud API integration — webhook
verification, incoming message handling, and outbound replies.

**What's in this commit:**

- `app/api/webhook.py` — GET (verification) + POST (message handler)
- `app/services/whatsapp.py` — send text messages via Meta Graph API
- `app/core/config.py` — Pydantic Settings for env-based secrets
- `app/main.py` — wired webhook router and structured logging
- `.env.example` — template for all required env vars

> [!NOTE]
> The webhook verify token in `.env` **must** match the value
> entered in the Meta App Dashboard under WhatsApp → Configuration.

**View diff:**

```bash
# Changes from main
git diff 007f777..ebeaee1

# Just this commit
git show ebeaee1
```

<!-- GitHub: https://github.com/OWNER/REPO/compare/007f777..ebeaee1 -->

---

## Pending (unstaged on `develop`)

- **Conversation and image storage:** Added SQLite/PostgreSQL storage with per-user isolation.
- **Persistent Identification (`wa_id`):** Switched from phone number to `wa_id` as the primary identifier to track users across phone number changes. Updated models, storage services, and media directory naming.


---

## Linking Strategies

Once a remote is configured, replace the HTML comments above with
live links. Here are the options:

| Platform | Commit URL | Diff / Compare URL |
|---|---|---|
| **GitHub** | `https://github.com/OWNER/REPO/commit/<hash>` | `https://github.com/OWNER/REPO/compare/<hash1>..<hash2>` |
| **GitLab** | `https://gitlab.com/OWNER/REPO/-/commit/<hash>` | `https://gitlab.com/OWNER/REPO/-/compare/<hash1>...<hash2>` |
| **Bitbucket** | `https://bitbucket.org/OWNER/REPO/commits/<hash>` | `https://bitbucket.org/OWNER/REPO/branches/compare/<hash2>..<hash1>` |

**Recommended approach:** Use a `REPO_URL` variable at the top of this
file and construct links from it. Once you push to a remote, update
the variable and uncomment the links.
