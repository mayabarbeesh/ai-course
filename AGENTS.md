# AGENTS.md — Task Tracker

Repo memory for AI coding agents working in this project via an
in-IDE/desktop agent tool with its own workspace, sidebar, and diff
review pane (the "Codex App" tool from Module 5's course materials, or
an equivalent). This plays the same role for that tool as `CLAUDE.md`
plays for Claude Code — the two files intentionally describe the same
project and should be kept in sync. If they ever disagree, trust the
actual code, not either file.

**Read-first guardrail:** before making any change or claim about this
project's behavior, read this file's relevant section AND the actual
source file it summarizes — do not answer from this file's description
alone, and do not answer from a generic prior about "how task tracker
apps usually work." This file is a summary, not a substitute for the
code. See `docs/architecture.md` for a worked example of how much a
plain, no-context answer about this project gets wrong.

## Stack

- Python 3.11+, FastAPI, Pydantic v2
- Uvicorn (ASGI server)
- Testing: pytest + FastAPI's `TestClient`
- Frontend: single-file vanilla HTML/CSS/JS, no build step, no framework
- No database or ORM — in-memory dict storage by design (see
  `docs/midcourse/mini-adr.md`); all data is lost on restart

## Run and test commands

- Backend: `uvicorn app.main:app --reload` → `http://127.0.0.1:8000`,
  docs at `/docs`
- Frontend: `cd frontend && python3 -m http.server 5500`, then browse to
  `http://localhost:5500/index.html` — must be served, not opened as
  `file://`; CORS is locked to exactly that origin
- Tests: `pytest -v` from the repo root
- Docker (local only): `docker build -t task-tracker .` then
  `docker run -p 8000:8000 task-tracker`

## Architecture

- `app/main.py` — FastAPI app + routes: `GET /health` and 5 REST routes
  under `/tasks`
- `app/models.py` — `TaskCreate`/`TaskUpdate`/`TaskResponse`, the
  `TaskStatus`/`TaskPriority` enums, tag validation, computed
  `is_overdue`
- `app/storage.py` — in-memory dict CRUD + filtering (status, priority,
  overdue, tag) via a predicate list
- `app/business_rules.py` — status-transition state machine
- `frontend/index.html` — Kanban board, drag-and-drop, create/edit modal
- `tests/test_tasks.py` — 29 tests; root `conftest.py` fixes `sys.path`
  so `from app import ...` resolves regardless of how pytest is invoked

## Business rules (verify against `app/business_rules.py` and
`app/models.py` before trusting a restated version of these)

- Status transitions allowed ONLY: `ToDo→InProgress`,
  `InProgress→Done`, `Done→InProgress`. Same-status and any other pair
  (e.g. `ToDo→Done` directly) are rejected with 422.
- Tags: trimmed, blank rejected, de-duplicated case-insensitively,
  capped at 10 tags / 30 chars each. A duplicate tag is silently
  de-duplicated, NOT rejected — a past AI-generated docstring claimed
  otherwise and was corrected during Module 4 (see
  `docs/module4-verification.md`).
- `is_overdue` is always computed from `due_date`/`status` — never
  stored, never passed in.

## Do-not rules — this repo is in "grading/governance" mode for Module 5

- **Do not modify `app/`, `frontend/`, or `tests/`.** Module 5's
  deliverables are documentation under `docs/` (plus this file and a
  `README.md` link). Any agent suggesting a code change here should be
  told the change is out of scope, not applied.
- Do not implement the "comments on a task" feature discussed in
  `docs/decisions/comments-feature-plan.md` — that document is a
  planning exercise only, explicitly not to be built this module.
- Do not add authentication, a database/ORM, or persistent storage
  without explicit approval — the in-memory design is a deliberate,
  documented decision, not an oversight.
- Do not add deployment/cloud infrastructure — this project is
  intentionally local-only for the course.
- Do not commit secrets, `.env`, `venv/`, `__pycache__/`,
  `.pytest_cache/`, or `.DS_Store` (see `.gitignore`).
- A tiny, explicitly-scoped security fix is the one exception to the
  no-code-changes rule above, and only when a human maintainer
  approves it after reading `docs/security-review.md`.
