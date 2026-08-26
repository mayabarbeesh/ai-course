# Module 4 Verification — DevOps, CI/CD, Documentation & Review

## 4.1 — CLAUDE.md: two verified interactions

**Q1: What status transitions are allowed, and what happens on an invalid one?**
CLAUDE.md claims: only `ToDo→InProgress`, `InProgress→Done`, and
`Done→InProgress` are allowed; anything else (including same-status) is
rejected with `422`.
Verified against `app/business_rules.py`:
```
VALID_TRANSITIONS = frozenset({
    (TaskStatus.TODO, TaskStatus.IN_PROGRESS),
    (TaskStatus.IN_PROGRESS, TaskStatus.DONE),
    (TaskStatus.DONE, TaskStatus.IN_PROGRESS),
})
```
Matches exactly. ✅

**Q2: What does `GET /tasks` return with no filters, and what filters exist?**
CLAUDE.md claims: returns all tasks; supports `status`, `priority`,
`overdue`, and `tag` filters.
Verified against `app/main.py`'s `list_tasks` signature and
`app/storage.py`'s `get_all_tasks` signature — both take exactly those
four optional parameters. Matches exactly. ✅

## 4.2 — CI pipeline

`.github/workflows/ci.yml` inspected against the "reject these
immediately" checklist:

| Red flag | Present? |
|---|---|
| `continue-on-error` | No |
| `\|\| true` | No |
| `--exit-zero` or similar | No |
| Floating/vague Python version | No — pinned to `"3.11"` |
| Missing push or PR trigger | No — has both `push` (any branch) and `pull_request` into `main` |
| Deployment steps | No |

**Green → red → green proof: PENDING — needs Maya to push and check
GitHub Actions.** See the chat for the exact commands (push branch,
deliberately break a test and push, revert and push again). Fill in the
actual run links/screenshots here once done.

## 4.3 — Docker security log

| Check | Status |
|---|---|
| Non-root user | Dockerfile creates and switches to `USER app` before `CMD`. **Runtime confirmation (`docker exec tt-dev whoami` → `app`) is PENDING — needs Maya's local Docker.** |
| Slim runtime base | Confirmed — runtime stage is `FROM python:3.11-slim` (explicit, not `latest`). |
| No baked secrets | Confirmed — the runtime stage only `COPY`s `/install` (deps) and `app/`; `.env`, `.git`, tests, frontend, and docs are never copied in, and `.dockerignore` excludes them from the build context too. |

## 4.4 — Documentation verification

**Diff inspected first:** the docstring commit only added docstrings and
comments to `app/main.py`, `app/models.py`, `app/storage.py`, and
`app/business_rules.py` — no application logic changed. Confirmed via
`py_compile` (no syntax change beyond docstrings) and a manual read of
the diff.

**Docstrings checked against actual code (3+):**

| Docstring claim | Code actually does | Result |
|---|---|---|
| `create_task` raises 422 for a blank, **duplicate**, or over-limit tag | `_normalize_tags` silently **de-duplicates** (case-insensitively) rather than rejecting a duplicate — only a blank tag or exceeding 10 tags/30 chars raises | **Mismatch found and fixed** — docstring corrected to say duplicates are silently merged, not rejected |
| `update_task` (main.py) treats a same-status PATCH as an invalid transition | `validate_status_transition` rejects `(current, new)` pairs not in `VALID_TRANSITIONS`, and `(X, X)` is never in that set for any status `X` | Matches ✅ |
| `get_all_tasks` filters combine with AND, not OR | Implemented as `all(f(task) for f in filters)` | Matches ✅ |
| `delete_task` route returns 204 with no body | `status_code=status.HTTP_204_NO_CONTENT`, function returns `None` | Matches ✅ |

**FastAPI `/docs` comparison: PENDING** — Maya should open
`http://127.0.0.1:8000/docs` with the backend running and confirm the new
docstrings appear as each route's description, and that the example
status codes (201 create, 200 list/get/patch, 204 delete, 422 validation
errors) match what's shown.

**README clean-mental-model check:** re-read README.md top to bottom as
if setting the project up for the first time — Setup → Running the
backend → Running the frontend → Running the tests → Continuous
Integration → Running with Docker → Features → API docs → Project
structure → Scope. No missing steps found; every command referenced a
file that exists in the repo.

## 4.5 — AI-assisted code review (triage)

**Diff reviewed:** commit `52e7849`, "Add due dates/overdue filter and
tags/labels features" (backend models/storage/main + frontend + tests —
a real, substantial diff, not a toy one).

| # | Comment | Bucket | Action |
|---|---|---|---|
| 1 | The backend's `GET /tasks?tag=` filter does an **exact** case-insensitive match, but the frontend's client-side tag filter (`applyFilters`) does a **substring** match (`.includes()`). Same "tag filter" feature, two different matching rules depending on whether you hit the API directly or use the board's own filter box. | **Useful** | Not fixed in this pass — the two features' accepted acceptance criteria only specified exact match for the API. Recorded as an open question in `docs/decisions/docker-and-ci-setup.md`'s spirit of "what's unresolved" (see the technical note for the actual open item, filed against the mid-course feature instead since that's where it originates). |
| 2 | No test exercises the *combined* `overdue` + `tag` filter through the real API (`GET /tasks?overdue=true&tag=x`) — only through a manual storage-layer smoke test during development. | **Useful** | Not added in this pass; recorded as a follow-up test to add. |
| 3 | `get_all_tasks`'s pre-refactor sequential `if: results = [...]` reassignments are more verbose than necessary. | **Noise** | Skipped — a style preference, and it was independently addressed by the later "simplify get_all_tasks filtering with a predicate list" refactor commit already on this branch. |
| 4 | "`tags: list[str] = []` is the classic Python mutable-default-argument bug — every task will share and mutate the same list." | **Wrong** | Misreads Pydantic v2, which deep-copies mutable field defaults per model instance (unlike a plain Python function default). Verified: created two `TaskCreate` instances, mutated one's `.tags`, confirmed the other's `.tags` was unaffected and the two lists are different objects (`is` → `False`). No fix needed. |
| 5 | "`editingOriginalStatus` (frontend) is never reset when the modal is closed via Cancel, so a stale status from a previous edit could leak into the next save." | **Wrong** | Misreads control flow. `openModal()` unconditionally sets `editingOriginalStatus` on every open — both the `create` branch (`= null`) and the `edit` branch (`= task.status`) — so any stale value from a cancelled prior edit is always overwritten before it can be read again. No fix needed. |

**Personal AI-review rule:** I will use AI review for broad first-pass
coverage across a diff, but I will only act on a comment after tracing it
against the actual code myself — as items 4 and 5 above show, a
confident-sounding comment can misread the code just as easily as it can
catch something real.

## Pending — to fill in after running the commands from the chat

- [ ] CI green run link/screenshot
- [ ] CI red run link/screenshot (deliberate break)
- [ ] CI green-again run link/screenshot (after revert)
- [ ] `docker exec tt-dev whoami` output
- [ ] `/docs` Swagger UI screenshot or note confirming docstrings show up
