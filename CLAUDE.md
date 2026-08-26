# CLAUDE.md — Task Tracker

Project memory for AI coding assistants working in this repo. This
describes the actual current state of THIS project, not a generic
FastAPI app — verify against the files named below before trusting a
claim that contradicts this file.

## Stack

- Python 3.11+ (developed/tested on 3.13.5 locally), FastAPI, Pydantic v2
- Uvicorn (ASGI server)
- Testing: pytest + FastAPI's `TestClient` (httpx under the hood)
- Frontend: vanilla HTML/CSS/JS, single file, no build step, no framework
- No database or ORM — in-memory dict storage by design (see
  `docs/midcourse/mini-adr.md`); data is lost on restart

## Run and test commands

- Backend: `uvicorn app.main:app --reload` — serves `http://127.0.0.1:8000`,
  interactive docs at `/docs`
- Frontend: must be served (not opened as `file://`) on exactly
  `http://localhost:5500`, e.g. `cd frontend && python3 -m http.server 5500`
  — CORS is locked to that one origin
- Tests: `pytest -v` from the repo root

## Architecture

- `app/main.py` — FastAPI app + routes: `GET /health`, and 5 REST routes
  under `/tasks` (`POST`, `GET` list with filters, `GET /{id}`,
  `PATCH /{id}`, `DELETE /{id}`)
- `app/models.py` — Pydantic models: `TaskCreate`, `TaskUpdate`,
  `TaskResponse`, `TaskStatus`/`TaskPriority` enums, `due_date` (optional
  date), `tags` (validated `list[str]`), computed `is_overdue` field
- `app/storage.py` — in-memory dict-backed CRUD + filtering (status,
  priority, overdue, tag) via a predicate list
- `app/business_rules.py` — status-transition validation
  (`VALID_TRANSITIONS`)
- `frontend/index.html` — single-file Kanban board: fetch/render,
  drag-and-drop with optimistic update + rollback, create/edit modal
- `tests/` — `conftest.py` (fixtures) + `test_tasks.py` (29 tests)
- `conftest.py` (repo root) — inserts the repo root onto `sys.path` so
  `from app import ...` resolves regardless of how pytest is invoked
- `docs/midcourse/` — mid-course project docs (user stories, mini-ADR,
  prompt log, verification, reflection) for the due-dates/tags features

## Business rules

- Task status values: `ToDo`, `InProgress`, `Done`
- Allowed transitions ONLY: `ToDo→InProgress`, `InProgress→Done`,
  `Done→InProgress`
- A same-status "transition" (e.g. `ToDo→ToDo`) is rejected with `422`
- Any other transition (e.g. `ToDo→Done` directly) is rejected with `422`
- Tags: trimmed, blank tags rejected, de-duplicated case-insensitively,
  capped at 10 tags / 30 characters each
- `due_date`: optional ISO date (`YYYY-MM-DD`); `is_overdue` is always
  computed (past `due_date` AND `status != Done`) — never stored, so it
  can't go stale

## UI states / frontend behavior

- Board: 3 columns (`ToDo`/`InProgress`/`Done`), loading/error/empty
  states surfaced via `#board-status`
- Drag-and-drop: optimistic status update, rolled back on a failed PATCH
- Create/edit modal: editing a task only sends `status` in the PATCH body
  if the dropdown value actually changed from what was loaded — sending
  it unconditionally used to trip the same-status-transition rejection
- Overdue pill + tag chips render on cards; "Show overdue only" checkbox
  and a tag-text filter sit above the board (client-side filtering over
  the already-fetched task list)

## CORS / local dev notes

- Backend CORS (`app/main.py`) allows exactly `http://localhost:5500`.
  Opening `frontend/index.html` as a local file, or serving it on a
  different port, will cause `400 Bad Request` on preflight `OPTIONS`
  requests.

## Do-not rules

- Do not add authentication, a database/ORM, or persistent storage
  without explicit approval — the in-memory design is intentional (see
  the Module 1 ADR referenced in `docs/midcourse/mini-adr.md`)
- Do not add deployment steps/config unless explicitly requested — this
  project is intentionally local-only for the course
- Do not change frontend UI/styling unrelated to the task at hand
- Do not commit secrets, `.env`, `venv/`, `__pycache__/`,
  `.pytest_cache/`, or `.DS_Store` (see `.gitignore`)
