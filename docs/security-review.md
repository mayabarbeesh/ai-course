# Security Review — Task Tracker

Module 5 deliverable. This is a documentation-only exercise: it
produces findings and a prioritized backlog, but implements no code
changes (see `AGENTS.md` — Module 5 keeps `app/`, `frontend/`, and
`tests/` untouched).

Scope: the current backend (`app/`), the Dockerfile, and CI config, as
they exist on the `module-4-devops` branch this branches from. The
frontend and course docs are out of scope for this review.

## 1. AI-generated findings

Produced by asking an AI assistant (this session) to review
`app/main.py`, `app/models.py`, `app/storage.py`,
`app/business_rules.py`, `Dockerfile`, and `requirements.txt` for
security issues, before any manual verification.

| # | AI finding | Severity (as reported) |
|---|---|---|
| 1 | No authentication or authorization on any endpoint — anyone who can reach the API can create, read, update, or delete any task | High |
| 2 | No rate limiting on `POST /tasks` — since storage is an unbounded in-memory dict, repeated requests can grow memory without limit | Medium |
| 3 | `description` has no maximum length, unlike `title` (200 chars) and tags (30 chars each) — a client can submit an arbitrarily large string per field | Medium |
| 4 | `assignee` has no maximum length or format validation | Low |
| 5 | CORS is hardcoded to `http://localhost:5500` — will silently break (not silently open up) if the frontend is ever served from a different origin | Low |
| 6 | Dependencies in `requirements.txt` are unpinned, so a vulnerable transitive version could be installed without anyone noticing | Medium |
| 7 | `GET/PATCH/DELETE /tasks/{id}` echo the requested `task_id` back in the 404 detail message, which could be used to enumerate valid task IDs | Low |
| 8 | `.env.example` is committed but empty, despite `app/main.py` reading a `PORT` variable — suggests undocumented configuration that could hide a secret elsewhere | Low |

## 2. Manual verification of each AI finding

| # | Verdict | Evidence |
|---|---|---|
| 1 | **Confirmed, but accepted risk** | No `Depends()`/auth middleware anywhere in `app/main.py`; every route is open. This is a deliberate, documented Module 1 decision (single shared task list, no user accounts — see `docs/midcourse/mini-adr.md`), not an oversight. Confirmed as true, but it is a known and accepted trade-off, not a new discovery. |
| 2 | **Confirmed** | `storage.add_task` (`app/storage.py`) appends to `_tasks: dict` with no size cap and no cleanup path. A script issuing repeated `POST /tasks` calls would grow the dict without bound until the process runs out of memory. Real gap, currently undocumented as an accepted risk. |
| 3 | **Confirmed** | `TaskCreate.description: Optional[str] = ""` in `app/models.py` has no `field_validator` and no length constraint, unlike `title` (200-char cap in `validate_title`) and tags (30-char cap in `_normalize_tags`). Verified by reading the model directly — no validator exists for this field. |
| 4 | **Confirmed** | Same pattern: `assignee: Optional[str] = None` has no validator at all in `app/models.py`. |
| 5 | **Confirmed, correctly scoped as low** | `app/main.py`: `allow_origins=["http://localhost:5500"]` is a literal, not read from an environment variable. Correctly flagged as a portability/config issue, not an active vulnerability — a hardcoded allowlist fails closed, it doesn't fail open. |
| 6 | **Wrong** | Checked `requirements.txt` directly: every dependency is pinned to an exact version (`fastapi==0.141.1`, `uvicorn[standard]==0.52.4`, `pydantic==2.13.4`, `python-dotenv==1.2.3`), with a comment noting when they were pinned. The AI finding was generated from a generic "check for pinned deps" heuristic without actually reading the file's content — it did not hold up against the real file. |
| 7 | **Overstated / mostly moot** | Technically true that the 404 detail includes the caller's own `task_id`, but this is not a meaningful information leak: (a) the attacker already knows the ID they sent, this doesn't reveal any ID they didn't already have; (b) because of finding #1, `GET /tasks` with no filters already returns every task in the system with no auth — there is no confidentiality boundary here for ID-guessing to break in the first place. This finding is subsumed by #1, not independently actionable. |
| 8 | **Noise** | `.env.example` being empty is a minor documentation gap (it should probably document `PORT`), but there is no evidence anywhere in the repo of an actual secret, an undocumented credential, or any other configuration beyond `PORT`. Speculative, not a finding. |

## 3. Findings the AI pass missed (found by reading the code manually)

| # | Finding | Notes |
|---|---|---|
| M1 | No application- or server-level request body size limit | Pairs with #3/#4 above — even if every individual field were capped, there's currently no cap on the *number* of tasks or the overall request size at the ASGI/uvicorn level. |
| M2 | No audit trail / structured logging of who changed what | Not actionable today (there's no concept of "who" without auth — see #1), but worth naming now so it isn't rediscovered as a surprise if auth is ever added later. |
| M3 | The Dockerfile `HEALTHCHECK` only confirms the process is listening on `/health`, not that the app can actually serve real routes | `docker-and-ci-setup.md` (Module 4) already documents this Dockerfile; this review adds the observation that a routing regression breaking every `/tasks` route would NOT be caught by the current health check. |

## 4. Top-3 prioritized backlog

These are documented recommendations for a future module, not changes
made in this one — Module 5 is explicitly documentation-only for this
repo.

1. **Add explicit length caps to `description` and `assignee`**, matching the existing pattern already used for `title` and `tags` in `app/models.py`. Lowest-effort, closes the two concretely confirmed input-validation gaps (#3, #4).
2. **Record "no auth, no rate limiting" as an explicit accepted risk in the ADR**, not just an implicit omission. Findings #1 and #2 are both real, but the project's existing ADR (`docs/midcourse/mini-adr.md`) never states them as considered-and-rejected — it should, so a future contributor doesn't have to rediscover them.
3. **Add a request-level size limit before any deployment beyond localhost** (M1), tracked as a pre-deployment checklist item rather than urgent work — the project is documented as local-only for the course, so this is a "before this ever leaves localhost" item, not a today item.
