# Code Directory for Meta-Framework Reference Implementation

This directory contains modular, configurable components of the Reference Implementation.

## Configuration-Driven Architecture

All components (dashboard, ecosystems) reference a shared configuration file:
```
config/ri_config.yaml
```

### Benefits:
- Centralized control of service names, ports, and metadata
- Easy to add new ecosystems by updating the config
- Shared IAM and dashboard settings
- Enables scalable traceability experimentation

## Structure

- `dashboard/` — Admin UI (Streamlit-based)
- `ecosystem-x/` — Starter ecosystem (Flask-based UI)
- `config/` — Shared YAML config used by all services

## How to Launch

Navigate to any service and run:

```bash
docker build -t [service] .
docker run -p [port]:[port] -v $(pwd)/../config:/app/config [service]
```

Future versions will include Compose templates and orchestration tools.