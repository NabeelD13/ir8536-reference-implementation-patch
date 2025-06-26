# Ecosystem-X Node

This is a FastAPI-based traceability node for the NIST IR 8536 Reference Implementation.

## Features

- View and manage traceability scripts via a web UI
- Dynamic ecosystem config loading (`ri_config.yaml`)
- Modular and container-ready

## Running Locally

```bash
docker-compose up --build
```

Access the UI at: http://localhost:8000

API Endpoints
- GET /config: Load ecosystem configuration
- GET /scripts: Get current scripts
- POST /scripts: Save a new script