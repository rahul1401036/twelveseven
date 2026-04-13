# DataContracter

DataContracter is an agentic data contract enforcer that helps data teams prevent breaking schema changes before they reach analytics systems.

## What is in this repository

- FastAPI backend for contract validation and enforcement.
- ODCS v3.1.0 focused contract parsing and checks.
- Circuit-breaker style API responses for CI integration.

## Quick start

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the backend:

```bash
uvicorn app.main:app --reload
```

Run with Docker Compose:

```bash
docker compose up -d --build
```

Stop Docker Compose services:

```bash
docker compose down
```

Open API docs:

- http://127.0.0.1:8000/docs

## Documentation

- Backend architecture and operations guide: BACKEND_README.md
- Product concept and plan: myPlan/plan_A.md