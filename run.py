#!/usr/bin/env python3
"""Unified run script for AMD WhatsApp Bot.

Usage:
    python run.py                          # dev + local (default)
    python run.py --env prod --runtime docker
    python run.py --down
    python run.py --env dev --runtime docker --build

Flags:
    --env       dev | prod              (default: dev)
    --runtime   local | docker          (default: local)
    --build     Force-rebuild containers
    --down      Stop all services and exit
    --logs      Start the PLG logging stack (Grafana, Loki, Promtail)
"""

import argparse
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))

def _load_app_name() -> str:
    """Extract app name from metadata config without requiring PyYAML."""
    path = os.path.join(ROOT, "config", "app.yaml")
    if os.path.exists(path):
        import re
        with open(path, "r", encoding="utf-8") as f:
            # Match 'name:' with optional leading space and captured value in quotes
            match = re.search(r'^\s*name:\s*"([^"]+)"', f.read(), re.MULTILINE)
            if match:
                return match.group(1)
    return "WhatsApp AI Assistant"

# ### Infrastructure Defaults (Dev) ###
DEV_DEFAULTS = {
    # DATABASE_URL points to localhost for local runtime
    "DATABASE_URL": "postgresql+asyncpg://bot:bot@localhost:5432/wabot",
    "STORAGE_BACKEND": "s3",
    "S3_ENDPOINT": "http://localhost:9000",
    "S3_ACCESS_KEY": "minioadmin",
    "S3_SECRET_KEY": "minioadmin",
    "S3_BUCKET": "wa-media",
    "QDRANT_URL": "http://localhost:6333",
    "APP_ENV": "dev",
}



# ### Helpers ###


def run(cmd: list[str], check: bool = True, **kwargs):
    """Run a subprocess command, printing it first."""
    print(f"\n→ {' '.join(cmd)}")
    return subprocess.run(cmd, check=check, cwd=ROOT, **kwargs)


def compose_files(env: str) -> list[str]:
    """Return the list of compose file flags for the given env."""
    base = os.path.join(ROOT, "docker-compose.yml")
    override = os.path.join(ROOT, f"docker-compose.{env}.yml")
    return ["-f", base, "-f", override]


def ensure_env_file(env: str):
    """Copy .env.{env} → .env if .env does not exist."""
    dot_env = os.path.join(ROOT, ".env")
    template = os.path.join(ROOT, f".env.{env}")

    if not os.path.exists(dot_env):
        if not os.path.exists(template):
            print(f"✗ Template {template} not found.")
            sys.exit(1)
        shutil.copy(template, dot_env)
        print(f"✓ Created .env from .env.{env}")
    else:
        print("✓ .env already exists — using it as-is")


def infra_services(env: str) -> list[str]:
    """Return the names of infrastructure services for the env."""
    if env == "dev":
        return ["postgres", "minio", "qdrant"]
    return []


def wait_for_services(services: list[str], timeout: int = 60):
    """Wait until Docker healthchecks pass for all services."""
    if not services:
        return

    print(f"\n⏳ Waiting for services: {', '.join(services)}")
    start = time.time()

    while time.time() - start < timeout:
        all_healthy = True
        for svc in services:
            result = subprocess.run(
                ["docker", "inspect", "--format", "{{.State.Health.Status}}", svc],
                capture_output=True,
                text=True,
            )
            status = result.stdout.strip()
            if status != "healthy":
                all_healthy = False
                break

        if all_healthy:
            print("✓ All services healthy")
            return

        time.sleep(2)

    print("✗ Timed out waiting for services")
    sys.exit(1)


# ### Commands ###


def cmd_up(env: str, runtime: str, build: bool, logs: bool):
    """Start the project."""
    ensure_env_file(env)
    compose = compose_files(env)
    infra = infra_services(env)
    container_names = {
        "postgres": "amd-wa-postgres",
        "minio": "amd-wa-minio",
        "qdrant": "amd-wa-qdrant",
    }

    cmd_prefix = ["docker", "compose"]
    if logs:
        cmd_prefix.extend(["--profile", "logging"])

    if runtime == "docker":
        # Everything in Docker
        cmd = cmd_prefix + compose + ["up", "-d"]
        if build:
            cmd.append("--build")
        run(cmd)
        print("\n✓ All services running in Docker")
        print("  Health check: curl http://localhost:8000/health")

    elif runtime == "local":
        if infra or logs:
            # Start only infra services (and logging if requested) in Docker
            cmd = cmd_prefix + compose + ["up", "-d"] + infra
            if build:
                cmd.append("--build")
            run(cmd)
            wait_for_services(
                [container_names[s] for s in infra if s in container_names]
            )

        # Inject dev defaults for local runtime if not already in .env
        if env == "dev":
            for key, val in DEV_DEFAULTS.items():
                if key not in os.environ:
                    os.environ[key] = val
                    print(f"  → Setting {key}={val} (default)")

        # Run app locally via Poetry
        print("\n🚀 Starting app with Poetry (Ctrl+C to stop)\n")
        try:
            run(["poetry", "run", "uvicorn", "app.main:app", "--reload",
                 "--host", "127.0.0.1", "--port", "8000"])
        except KeyboardInterrupt:
            print("\n\n⏹  App stopped.")


def cmd_down(env: str, logs: bool):
    """Stop all services."""
    compose = compose_files(env)
    cmd = ["docker", "compose"]
    if logs:
        cmd.extend(["--profile", "logging"])
    run(cmd + compose + ["down"], check=False)
    print("✓ All services stopped")


# ### Main ###


def main():
    app_name = _load_app_name()
    parser = argparse.ArgumentParser(
        description=f"{app_name} — unified run script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--env",
        choices=["dev", "prod"],
        default="dev",
        help="Environment (default: dev)",
    )
    parser.add_argument(
        "--runtime",
        choices=["local", "docker"],
        default="local",
        help="Runtime mode (default: local)",
    )
    parser.add_argument(
        "--build",
        action="store_true",
        help="Force-rebuild containers",
    )
    parser.add_argument(
        "--down",
        action="store_true",
        help="Stop all services and exit",
    )
    parser.add_argument(
        "--logs",
        action="store_true",
        help="Start the logging stack (Grafana/Loki/Promtail)",
    )
    args = parser.parse_args()

    if args.down:
        cmd_down(args.env, args.logs)
    else:
        cmd_up(args.env, args.runtime, args.build, args.logs)


if __name__ == "__main__":
    main()
