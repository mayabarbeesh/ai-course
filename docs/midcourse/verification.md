# Verification — Mid-Course Project

## Important note on how backend verification was done

The AI assistant's own working sandbox has no network access, so FastAPI/
pytest could not be installed or executed there directly. Backend
correctness was instead verified two ways:

1. **Direct logic checks** against `app/models.py` and `app/storage.py`
   (both of which only need `pydantic`, which *was* available) — running
   the actual validators, the actual `is_overdue` computed field, and the
   actual `get_all_tasks` filtering logic with real inputs and asserting
   on the real outputs. This is not a substitute for running the pytest
   suite through FastAPI's `TestClient`, but it does exercise the same
   code paths the new pytest tests exercise.
2. **Syntax/structure checks**: `python -m py_compile` on every changed
   Python file, and a tag-balance + `node --check` pass on
   `frontend/index.html`'s HTML and embedded JS.

**Action needed from Maya before submitting:** run the real pytest suite
in a terminal with the project's actual dependencies installed (this
confirms the 29 tests — 18 original + 11 new — pass for real, not just in
the logic-level checks above), and do the manual browser checks listed
below. See "Pending — to fill in" at the bottom.

## Baseline check

Before any feature work, the Module 1-3 app already had:
- `GET /health` working end-to-end (verified in Module 1).
- 5 REST endpoints (`POST/GET/GET-by-id/PATCH/DELETE /tasks`) with
  status-transition business rules (Module 2).
- A working Kanban frontend with fetch/render, drag-and-drop, and a
  create/edit modal, CORS-connected to the backend (Module 3).
- An 18-test pytest suite, confirmed passing on Maya's machine earlier in
  this course (17/17 after the duplicate-route fix in Module 2, then 18/18
  after the `test_patch_empty_body_returns_200_and_unchanged_task` test
  added in Module 3's E2 step).

This 18-passing state is `docs/midcourse`'s baseline and is reproduced
exactly by the `Baseline: Module 1-3 Task Tracker` commit at the root of
the `mid-course-project` branch, before either new feature was added.

## Backend logic verification (this session, sandbox-level)

All of the following were run against the real `app/models.py` and
`app/storage.py` and passed:

- Valid `due_date` parses to a `date`.
- Invalid `due_date` format (`"26-08-2026"`) raises a validation error.
- A blank tag (`"   "`) raises a validation error; more than 10 tags
  raises a validation error.
- Tags are trimmed and de-duplicated case-insensitively
  (`["  Urgent ", "urgent", "bug"]` → `["Urgent", "bug"]`).
- `is_overdue` is `True` only for a past `due_date` with `status != Done`;
  `False` for a past due date on a `Done` task, a future due date, or no
  due date at all.
- `is_overdue` appears correctly in `model_dump()` output (i.e. it will
  serialize in the real JSON response).
- `get_all_tasks(overdue=True)` / `overdue=False` return the right subset.
- `get_all_tasks(tag="bug")` and `tag="BUG"` both return the right subset
  (case-insensitive).
- Updating an unrelated field (e.g. `priority`) preserves `tags` and
  `due_date` on the same task.
- Combined filters (`priority="High", overdue=True`) return only the task
  matching both.

## Break Test evidence (≥2 tests)

**Break Test 1 — overdue comparison.** Deliberately changed
`self.due_date < date.today()` to `self.due_date > date.today()` in
`is_overdue`. Re-ran the equivalent of
`test_list_tasks_filter_overdue_true_returns_only_overdue`:

```
TEST FAILED FOR THE RIGHT REASON: FAIL (as expected): got ['future one'] instead of ['overdue one']
```

Restored the correct `<` comparison and re-ran the same check:

```
PASSES AGAIN AFTER FIX: ['overdue one']
```

**Break Test 2 — blank-tag rejection.** Deliberately removed the
`if not stripped: raise ValueError(...)` check from `_normalize_tags`.
Re-ran the equivalent of `test_create_task_with_blank_tag_returns_422`:

```
TEST FAILED FOR THE RIGHT REASON: no ValidationError raised; blank tag silently accepted -> ['ok', '']
```

Restored the check and re-ran:

```
PASSES AGAIN AFTER FIX: raises ValidationError as expected
```

Both breaks target the exact logic the new pytest tests
(`test_list_tasks_filter_overdue_true_returns_only_overdue` and
`test_create_task_with_blank_tag_returns_422`) are meant to catch, so this
is direct evidence those two tests fail for the right reason before the
feature exists and pass once it's implemented correctly.

## Behavior contract: before / after refactor

`get_all_tasks` was refactored from four sequential
`if condition: results = [...]` reassignments into a list of filter
predicates combined with `all()`. The contract checked before shipping
the refactor (same assertions, same inputs, run against both versions):

| Check | Before refactor | After refactor |
|---|---|---|
| `overdue=True` returns only the overdue task | pass | pass |
| `overdue=False` returns the non-overdue tasks | pass | pass |
| `tag="bug"` exact match | pass | pass |
| `tag="BUG"` case-insensitive match | pass | pass |
| `priority="High", overdue=True` combined filter | pass | pass |
| unrelated update preserves `tags`/`due_date` | pass | pass |

No behavior changed; the refactor is a pure internal simplification.

## Manual browser checks

**Pending — to fill in.** With the backend running (`uvicorn app.main:app
--reload`) and `frontend/index.html` open:

- [ ] Create a task with a due date in the past → card shows an "Overdue"
      pill.
- [ ] Create a task with a due date in the future → card shows a "Due:"
      pill, not overdue.
- [ ] Move an overdue task to Done (drag or edit) → overdue pill
      disappears.
- [ ] Check "Show overdue only" → only overdue cards remain visible.
- [ ] Create a task with tags `bug, backend` → both chips show on the
      card.
- [ ] Type `backend` into the tag filter → only matching cards remain
      visible.
- [ ] Edit an existing task (change only its description, not its status)
      and save → confirms the same-status PATCH fix works and the save
      doesn't get rejected.

## Real pytest run (all 29 tests, on Maya's machine)

Run on the `mid-course-project` branch, `/Users/mayabarbeesh/task-tracker`,
Python 3.13.5 / pytest 8.3.4 (anaconda `base` env):

```
$ pytest -v
collected 29 items
...
======================== 29 passed, 3 warnings in 0.10s ========================
```

All 18 original tests and all 11 new tests (due dates/overdue + tags)
pass. This confirms the sandbox-level logic checks earlier in this
document matched real behavior under FastAPI's actual `TestClient`.

Two pre-existing deprecation warnings appeared (unrelated to either new
feature, not introduced by this work):
- `starlette.testclient` warns that using `httpx` with it is deprecated in
  favor of a package called `httpx2`.
- `app/main.py` uses `fastapi.status.HTTP_422_UNPROCESSABLE_ENTITY`, which
  Starlette now prefers as `HTTP_422_UNPROCESSABLE_CONTENT`.

Both are non-blocking (the tests still pass) and out of scope for this
mid-course project's two features, so they were left as-is rather than
expanding scope to fix them.
