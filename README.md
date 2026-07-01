# TB Docker

Multi-service Docker application with shared utilities demonstrating Docker and Docker Compose best practices.

## Architecture

```
tb-docker/
├── shared/scripts/          # Reusable scripts shared by all services
│   ├── entrypoint.sh        # Env validation + dependency waiting
│   ├── healthcheck.sh       # Generic HTTP healthcheck
│   └── wait-for-it.sh       # TCP port readiness check
├── services/
│   ├── backend/             # Node.js REST API (Express + MySQL + Redis)
│   └── frontend/            # Node.js web UI (Express, SSR)
├── infra/
│   └── init.sql             # Database seed
├── docker-compose.yml       # Service orchestration
├── Makefile                 # Common commands
└── .env.example             # Environment template
```

## Shared Utilities

All services reuse the same scripts from `shared/scripts/` to eliminate duplication:

| Script | Purpose | Used by |
|---|---|---|
| `entrypoint.sh` | Validates `REQUIRED_VARS`, waits for `WAIT_HOSTS` via TCP, then runs `CMD` | backend, frontend |
| `healthcheck.sh` | `wget` against `HEALTHCHECK_PORT` + `HEALTHCHECK_PATH` | backend, frontend |
| `wait-for-it.sh` | Blocks until a `host:port` is reachable or times out | entrypoint.sh |

Both Dockerfiles share the same multi-stage pattern: **base** (Alpine + packages + scripts) -> **deps** (npm ci) -> **production** (copy deps + source).

## Quick Start

```bash
cp .env.example .env    # optional: edit defaults
make up                 # build & start all services
make health             # verify everything is running
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:3001
- Health check: http://localhost:3001/health

## Services

| Service | Port | Description |
|---|---|---|
| **frontend** | 3000 | Web UI - lists and creates items |
| **backend** | 3001 | REST API - CRUD for items with Redis caching |
| **database** | 3306 | MySQL 8 - persistent data storage |
| **redis** | 6379 | Redis 7 - response caching |

## API Endpoints

```
GET  /health       # Service health + dependency status
GET  /api/items    # List all items (cached)
POST /api/items    # Create item  { "name": "..." }
```

## Make Targets

```
make up        Start all services
make down      Stop all services
make build     Rebuild without cache
make logs      Tail logs
make restart   Restart services
make clean     Stop + remove volumes
make health    Check health endpoints
make help      Show all targets
```

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DB_PASSWORD` | `secret` | MySQL root password |
| `DB_NAME` | `app` | Database name |

---

## Docker & Docker Compose Overview

### What is Docker?

Docker is a platform for creating, distributing, and running applications inside containers. A container is an isolated environment containing everything an application needs to run, including libraries, dependencies, configurations, and necessary files.

### Image vs Container

An **image** is a ready-made template containing everything needed to run an application. A **container** is a running instance of that image. From a single image, multiple independent containers can be created.

### Dockerfile

A Dockerfile defines the instructions to build a Docker image, specifying the base image, copying project files, installing dependencies, setting environment variables, and defining the startup command.

### Docker Compose

Docker Compose manages multi-container applications via a single `docker-compose.yml` file. It handles networking, port mapping, volumes, and environment variables, allowing the entire infrastructure to start with one command.

## References

* Docker Documentation: https://docs.docker.com/
* Docker Hub: https://hub.docker.com/
* Docker Compose Documentation: https://docs.docker.com/compose/
