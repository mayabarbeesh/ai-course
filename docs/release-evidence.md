# Release Evidence

## Baseline

- Branch: `final-project`
- Date: 2026-08-26
- Local app run command: `uvicorn app.main:app --reload`
- `/health` result:
  ```
  HTTP/1.1 200 OK
  server: uvicorn
  content-type: application/json

  {"status":"ok","timestamp":"2026-08-26T17:36:46.459780+00:00"}
  ```
- Frontend check: opened `http://localhost:5500/index.html` (served via
  `python3 -m http.server 5500` from `frontend/`, not `file://`) —
  confirmed the 3-column Kanban board renders and the create/edit modal
  still opens and works.
- Test command: `pytest -v` (run from repo root)
- Test result: `29 passed, 3 warnings in 0.08s` — full pass, zero
  failures. The 3 warnings are pre-existing library deprecation notices
  (`starlette.testclient`'s httpx wrapper, and
  `HTTP_422_UNPROCESSABLE_ENTITY` being renamed upstream), not test
  failures and not introduced by final-project work.

## CI evidence

- Workflow file: `.github/workflows/ci.yml`
- Latest run link: https://github.com/mayabarbeesh/ai-course/actions/runs/32994908241
  — **Success**, `test` job passed in 19 seconds, triggered by the push
  of the `final-project` branch (commit `9e30434`).
- Test command used by CI: `pytest -v` (same command as the local run
  above, run inside the workflow's `ubuntu-latest` + Python 3.11
  environment)
- Shortcut check: no `continue-on-error`, no `|| true`, no
  `--exit-zero`; Python version is pinned (`3.11`, not `3.x`); the
  `pytest` step is not skipped or conditional. Verified by reading
  `.github/workflows/ci.yml` directly (also checked in Module 4 — see
  `docs/module4-verification.md`).

## Docker evidence

- Build command: `docker build -t task-tracker .` — succeeded, 15/15
  build steps completed (multi-stage: `python:3.11-slim` builder +
  runtime).
- Run command: `docker run -d --name tt-final -p 8000:8000 task-tracker`
- `/health` check (from inside the running container, via the mapped
  port):
  ```
  HTTP/1.1 200 OK
  server: uvicorn
  content-type: application/json

  {"status":"ok","timestamp":"2026-08-26T18:23:54.687582+00:00"}
  ```
- Non-root check: `docker exec tt-final whoami` → `app` (not `root`) —
  confirmed the container actually runs as the non-root user the
  Dockerfile creates, not just that the Dockerfile says it should.
- No-baked-secrets check: `docker exec tt-final ls -la /app` shows only
  the `app/` directory — no `.env`, `tests/`, `frontend/`, `docs/`, or
  `.git` present in the running container. Matches the `.dockerignore`
  and the Dockerfile's `COPY app/ ./app/` (nothing else is copied in).

## Documentation claim-vs-reality log

| Claim checked | Evidence used | Result | Change made, if any |
|---|---|---|---|
| README/AGENTS.md: `pytest -v` from the repo root runs the full test suite | Ran it for real in the terminal | Matches — 29 passed, 3 warnings, 0 failures | None |
| AGENTS.md/README: `GET /health` returns `{"status": "ok", "timestamp": <ISO8601>}` with HTTP 200 | `curl -i` against both the local dev server and the running Docker container | Matches exactly in both environments, byte-for-byte schema | None |
| README/Dockerfile comments: the runtime image "copies in only `app/` (no tests, frontend, docs, or `.env`)" and "runs as a non-root `app` user" | `docker exec tt-final whoami` and `docker exec tt-final ls -la /app` against the actual running container (not just reading the Dockerfile) | Matches exactly — `whoami` returned `app`, `/app` contains only the `app/` code | None |
| README: "CI runs the pytest suite on push and/or pull request" | Pushed `final-project` for real and checked the resulting GitHub Actions run | Matches — a real run fired automatically on push and passed | None |
