# Task Tracker API — Module 1 Skeleton

A minimal FastAPI project skeleton for the Task Tracker learning project.
This is Module 1: it stands up the app and a health-check endpoint only.
No CRUD endpoints, database, authentication, or frontend are included yet.

## Requirements

- Python 3.11+
- pip

## Setup

1. Create and activate a virtual environment (see Step 3 below for exact commands).
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Copy the example environment file and adjust if needed:
   ```
   cp .env.example .env
   ```

## Running the server

```
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## Testing the health endpoint

```
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "timestamp": "2026-08-26T12:00:00.123456+00:00"
}
```

## API docs (Swagger UI)

With the server running, open in your browser:

```
http://127.0.0.1:8000/docs
```

## Project structure

```
task-tracker/
├── app/
│   ├── __init__.py
│   └── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Scope

This skeleton intentionally excludes: CRUD endpoints, a database or ORM,
authentication, user accounts, Docker, cloud deployment, a frontend,
notifications, and real-time updates. These are out of scope for Module 1.
