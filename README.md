# Task Tracker

A small FastAPI + vanilla-JS Kanban task tracker, built incrementally
across a course (Modules 1-3) plus a mid-course project adding due
dates/overdue tracking and tags/labels.

- **Backend:** FastAPI, in-memory storage (no database — see
  `adr-0001-task-tracker-storage.md` if present, or the project history
  for the original ADR), Pydantic models, a small status-transition
  business rule.
- **Frontend:** a single self-contained `frontend/index.html` — no build
  step, no framework. Kanban board with drag-and-drop and a create/edit
  modal.
- **Tests:** pytest + FastAPI's `TestClient`, 29 tests covering CRUD,
  validation, status transitions, due dates/overdue, and tags.

## Requirements

- Python 3.11+
- pip

## Setup

1. Create and activate a virtual environment:
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   pip install pytest httpx
   ```
3. Copy the example environment file and adjust if needed:
   ```
   cp .env.example .env
   ```

## Running the backend

```
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`, with interactive docs at
`http://127.0.0.1:8000/docs`.

## Running the frontend

The frontend is a static file with no build step. Serve it with any static
file server so it runs on `http://localhost:5500` (the origin the backend's
CORS config currently allows) — for example, using VS Code's Live Server
extension, or:

```
cd frontend
python3 -m http.server 5500
```

Then open `http://localhost:5500/index.html` in your browser. Make sure
the backend (above) is running first.

## Running the tests

```
pytest -v
```

All 29 tests should pass: 18 covering the original CRUD/status-transition
behavior, plus 11 new tests covering due dates/overdue and tags/labels
(added as part of the mid-course project — see `docs/midcourse/`).

## Features

- Create, list (with filters), get, update, and delete tasks.
- Status workflow: `ToDo → InProgress → Done`, with `InProgress → ToDo`
  disallowed and same-status "transitions" rejected.
- **Due dates:** optional `due_date` on a task; `is_overdue` is computed
  automatically (past due and not `Done`); `GET /tasks?overdue=true`
  filters to just the overdue ones; overdue tasks are visually flagged on
  the board.
- **Tags:** optional list of tags per task (trimmed, de-duplicated,
  capped); `GET /tasks?tag=<name>` filters by tag; tags render as chips on
  each card, with a tag text filter on the board.

See `docs/midcourse/` for the user stories, design decisions, AI-assisted
prompt log, and verification evidence behind the two mid-course features.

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
│   ├── main.py            # FastAPI app + routes
│   ├── models.py           # Pydantic models (incl. due_date, tags, is_overdue)
│   ├── storage.py          # In-memory storage + filtering
│   └── business_rules.py   # Status-transition validation
├── frontend/
│   └── index.html          # Kanban board (HTML/CSS/JS, single file)
├── tests/
│   ├── conftest.py
│   └── test_tasks.py       # 29 tests
├── docs/
│   └── midcourse/          # Mid-course project documentation
│       ├── user-stories.md
│       ├── mini-adr.md
│       ├── prompt-log.md
│       ├── verification.md
│       └── reflection.md
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Scope

Out of scope for this project: a real database/ORM, authentication, user
accounts, Docker, cloud deployment, notifications, real-time updates, bulk
operations, saved views, comments, activity logs, and search across
combined filters beyond the status/priority/overdue/tag filters listed
above.
