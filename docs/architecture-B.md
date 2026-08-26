# Context Strategy B — Memory File Only

**Prompt given to the AI:** the same request, plus the full contents
of `AGENTS.md` (the project-memory summary), but none of the actual
source files.

## What the AI produced (summarized)

An accurate high-level architecture: FastAPI + Pydantic v2, in-memory
dict storage by deliberate design, five REST routes under `/tasks`,
the exact allowed status transitions, the tag validation limits (10
tags / 30 chars, de-duplicated case-insensitively), the frontend as a
single-file Kanban board with drag-and-drop, and the correct list of
do-not rules (no auth/DB without approval, no deployment).

## Accuracy check against the real project

| Claim | Real project | Verdict |
|---|---|---|
| Stack, storage model, routes | Matches exactly | Correct |
| Status transition rules | Matches `VALID_TRANSITIONS` exactly | Correct |
| Tag limits (10 / 30 chars, case-insensitive de-dupe) | Matches `_normalize_tags` exactly | Correct |
| Duplicate tag behavior (de-duplicated, not rejected) | Matches | Correct |
| Exact predicate-list filtering pattern in `storage.get_all_tasks` | Not mentioned — `AGENTS.md` says "filtering via a predicate list" but doesn't show the actual lambda-per-filter structure | Missing detail, not wrong |
| Exact computed-field mechanism for `is_overdue` (`@computed_field`, never stored) | Correctly stated that it's "always computed... never stored" | Correct, matches `app/models.py` |

## Takeaway

The memory file alone was accurate everywhere it made a claim — zero
wrong statements, unlike Strategy A. The gap isn't incorrectness, it's
resolution: `AGENTS.md` is a summary, so anything below the level of
detail it was written at (the exact shape of a helper function, not
just its behavior) simply isn't there to ask about. Good for
orientation and for any question the memory file's own claims can
answer directly; not sufficient for anything requiring the literal
code (a bug fix, a line-level code review, verifying a specific
implementation detail).
