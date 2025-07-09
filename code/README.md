# Code Directory for Meta-Framework Reference Implementation

This directory contains reference code that you can use to see how
multiple ecosystems can communicate with each other.

## Structure of the `code` directory

- `dashboard/` — Admin UI (Streamlit-based)
- `ecosystem-x/` — Starter ecosystems backend API
- `pythoncode` — The codebase on which the ecosystem backends and dashboard are run

## How to Launch

To launch the demo with three ecosystems and a dashboard, try launching
the `docker-compose.yml` file with Docker or Podman:

```shell
code/ $ podman compose -f docker-compose build
code/ $ podman compose -f docker-compose up
```

And then point a local web browser to http://localhost:1234
to view the dashboard.

