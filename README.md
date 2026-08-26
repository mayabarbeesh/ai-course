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

## Final Project

Branch reviewed: final-project

### What this submission demonstrates
- Existing Task Tracker app still runs inside the intended course scope.
- CI runs the pytest suite on push (and pull request to main).
- Docker image builds and runs with `/health` returning 200.
- AI review, security, and ownership evidence is in `docs/`.

### How to run locally
```
uvicorn app.main:app --reload
```
API at `http://127.0.0.1:8000`, docs at `/docs`. Serve the frontend
separately (see "Running the frontend" below) — do not open it as
`file://`.

### How to run tests
```
pytest -v
```
Real result on this branch: `29 passed, 3 warnings in 0.08s`.

### How to run with Docker
```
docker build -t task-tracker .
docker run -d --name tt-final -p 8000:8000 task-tracker
curl -i http://localhost:8000/health
docker exec tt-final whoami
docker stop tt-final && docker rm tt-final
```
Real result: `HTTP/1.1 200 OK` from `/health`, `whoami` returns `app`
(non-root).

### Evidence files
- [docs/release-evidence.md](docs/release-evidence.md)
- [docs/final-ai-review.md](docs/final-ai-review.md)
- [docs/ai-playbook.md](docs/ai-playbook.md)

### AI assistance summary
AI helped draft or review: CI workflow, Dockerfile, docstrings,
security review, architecture docs, governance docs, debugging (a
sandbox-specific git-checkout issue).
I verified the work by: running the real pytest suite, curling
`/health` against both the dev server and the live Docker container,
running `docker exec` checks against the running container, and
reading a real GitHub Actions run rather than trusting a described one.
One AI suggestion I rejected or corrected: a security finding claiming
`requirements.txt` was unpinned — false, verified by reading the file
directly (see `docs/final-ai-review.md`).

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

## Continuous Integration

A GitHub Actions workflow (`.github/workflows/ci.yml`) runs the test
suite automatically on every push and on pull requests into `main`: it
checks out the repo, sets up Python 3.11, installs
`requirements.txt` plus `pytest`/`httpx`, and runs `pytest -v`. A failing
test fails the workflow (no `continue-on-error` / `|| true` shortcuts).

## Running with Docker

Build and run the backend in a container:

```
docker build -t task-tracker:dev .
docker run --rm -d -p 8000:8000 --name tt-dev task-tracker:dev
curl -i http://localhost:8000/health
docker exec tt-dev whoami   # should print "app", not "root"
docker stop tt-dev
```

The image is a multi-stage build on `python:3.11-slim`: a builder stage
installs dependencies, and the runtime stage copies in only the compiled
dependencies and `app/` (no tests, frontend, docs, or `.env`), runs as a
non-root `app` user, and has a `HEALTHCHECK` against `/health`. See
[docs/decisions/docker-and-ci-setup.md](docs/decisions/docker-and-ci-setup.md)
for the reasoning behind these choices. The container only serves the backend API — the frontend is
still served separately per "Running the frontend" above.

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

## AI Governance & Security Review (Module 5)

Module 5 shifted from building features to evaluating AI-assisted work
on this project: a security review of the current backend, a log of
what's actually been shared with/received from AI tools (including one
real incident), a comparison of AI output quality under three different
levels of provided context, and a personal playbook of what worked and
what didn't. No application code changed for this module.

- [docs/security-review.md](docs/security-review.md) — AI-generated
  findings, manually verified, plus a prioritized backlog
- [docs/ai-usage.md](docs/ai-usage.md) — what's been shared with/received
  from AI tools, with risk levels, and a line-by-line trace of one
  accepted code block
- [docs/governance-worksheet.md](docs/governance-worksheet.md) — concrete
  rules derived from the log above
- [docs/decisions/comments-feature-plan.md](docs/decisions/comments-feature-plan.md) —
  two AI-generated plans for a hypothetical comments feature (generic vs.
  repo-grounded prompt), **not implemented**
- [docs/architecture.md](docs/architecture.md) — synthesis of three
  experiments (`docs/architecture-A.md`/`-B.md`/`-C.md`) on how much AI
  architecture explanations improve with more context
- [docs/ai-playbook.md](docs/ai-playbook.md) — one-page personal
  playbook and quick-reference decision card
- [AGENTS.md](AGENTS.md) — repo-memory file for AI agent tools (parallel
  to `CLAUDE.md`)

## API docs (Swagger UI)

With the server running, open in your browser:

```
http://127.0.0.1:8000/docs
```

## Project structure

```
task-tracker/
├── .github/
│   └── workflows/
│       └── ci.yml          # GitHub Actions: pytest on push / PR to main
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app + routes (docstrings on every route)
│   ├── models.py            # Pydantic models (incl. due_date, tags, is_overdue)
│   ├── storage.py           # In-memory storage + filtering
│   └── business_rules.py    # Status-transition validation
├── frontend/
│   └── index.html           # Kanban board (HTML/CSS/JS, single file)
├── tests/
│   ├── conftest.py
│   └── test_tasks.py        # 29 tests
├── conftest.py               # Root conftest: puts repo root on sys.path
├── docs/
│   ├── midcourse/            # Mid-course project documentation
│   │   ├── user-stories.md
│   │   ├── mini-adr.md
│   │   ├── prompt-log.md
│   │   ├── verification.md
│   │   └── reflection.md
│   ├── module4-verification.md  # Docstring/README claim-vs-reality log + review log
│   ├── security-review.md    # Module 5: AI findings + manual verification + backlog
│   ├── ai-usage.md           # Module 5: shared/received log + code-block trace
│   ├── governance-worksheet.md  # Module 5: concrete AI usage rules
│   ├── ai-playbook.md        # Module 5: personal playbook + decision card
│   ├── architecture.md       # Module 5: context-strategy synthesis
│   ├── architecture-A.md     # Module 5: zero-context experiment
│   ├── architecture-B.md     # Module 5: memory-file-only experiment
│   ├── architecture-C.md     # Module 5: memory-file + full-source experiment
│   └── decisions/
│       ├── docker-and-ci-setup.md      # Technical decision note (Module 4)
│       └── comments-feature-plan.md    # Module 5: planning exercise, not implemented
├── CLAUDE.md                 # Project memory for Claude Code
├── AGENTS.md                 # Project memory for other AI agent tools (Module 5)
├── Dockerfile                # Multi-stage build, non-root user, HEALTHCHECK
├── .dockerignore
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Scope

Out of scope for this project: a real database/ORM, authentication, user
accounts, cloud deployment, notifications, real-time updates, bulk
operations, saved views, comments, activity logs, and search across
combined filters beyond the status/priority/overdue/tag filters listed
above. (Docker was added in Module 4 for local containerized runs only —
see `docs/decisions/docker-and-ci-setup.md` — it is not a cloud
deployment. Comments were planned but explicitly not built in Module 5 —
see `docs/decisions/comments-feature-plan.md`.)
