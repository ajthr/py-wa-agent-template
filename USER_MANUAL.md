# User Manual — AMD WhatsApp Bot

Welcome to the AMD WhatsApp Bot! This living document explains how to use the advanced features provided in the repository, starting with our logging platform.

---

## 🔍 Log Management with Grafana + Loki

The bot uses the **PLG Stack** (Promtail, Loki, Grafana) to provide an advanced, isolated log management system that works in both Development and Production. 

### Why Grafana + Loki?
- **See all logs together**: Easily view logs from the bot, Database, MinIO, and Qdrant in one unified timeline.
- **Selectively grouped**: Filter logs by specific containers.
- **Zero-config architecture**: We use **Promtail** to automatically scrape your Docker containers. You do *not* need to install complex Docker plugins (which constantly break on Windows/macOS). 

### How to Start the Log Analyzer

Because logging is separated into its own compose file (`docker-compose.logging.yml`), you must explicitly turn it on using the `--logs` flag in the run script.

1. **Start the environment with logs enabled:**
   ```bash
   python run.py --logs
   ```
   *(This works for any runtime or environment combination, e.g., `python run.py --env prod --runtime docker --logs`).*

2. **Access Grafana:**
   - Open your browser and go to: **[http://localhost:3000](http://localhost:3000)**
   - **Username:** `admin`
   - **Password:** `admin` (it will prompt you to change it on first login).

3. **To stop the logs:**
   ```bash
   python run.py --down --logs
   ```

### Basic Usage in Grafana

Once logged into Grafana, you want to use the **Explore** tab to query your logs.

1. Click the **Explore** icon in the left-hand menu (it looks like a compass).
2. Look at the top-left dropdown and ensure the data source is selected as **Loki** (this is auto-provisioned for you).
3. Use the **Label Browser** or the query field to filter logs.

#### Example Queries (LogQL)

**1. Show logs for the FastAPI WhatsApp Bot only:**
```logql
{container="amd-wa-bot"}
```

**2. Show logs for ALL containers in this project (view them together):**
```logql
{project="amd-wa-bot"}
```

**3. Show logs for the PostgreSQL database:**
```logql
{container="amd-wa-postgres"}
```

**4. Find all errors across all containers:**
```logql
{project="amd-wa-bot"} |= "ERROR"
```

> **Tip:** LogQL is incredibly powerful. You can pipe outputs, extract JSON data, and even build metrics (like counting requests per minute) directly from these logs. 

---

## 🔗 References & Further Reading

- **Meta App Setup:** Need to know how to configure Meta's Webhooks? Check out [MANUAL_SETUP.md](MANUAL_SETUP.md).
- **Core Architecture & Tech Stack:** See [AGENT.md](AGENT.md) for how the data layer and async worker nodes are designed.
- **Running Environments (Dev vs Prod):** Check out [README.md](README.md) for a quick refresher on using the `run.py` script.
- **Grafana Loki Query Guide:** Want to master LogQL? See the [official guide here](https://grafana.com/docs/loki/latest/query/).
