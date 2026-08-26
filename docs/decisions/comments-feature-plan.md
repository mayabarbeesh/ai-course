# Planning Exercise: Adding Comments to a Task

**This feature is NOT implemented in Module 5 (or any module so far).**
This document compares two AI-generated implementation plans for a
hypothetical "add a comment thread to each task" feature, to evaluate
how much repo-specific context changes what an AI proposes. No code in
`app/`, `frontend/`, or `tests/` was changed to produce this document.

## Prompt A — generic, no repo context

Prompt given: *"Design a comments feature for a task tracker app where
users can comment on tasks."* No files, no architecture, no
constraints were provided.

Resulting plan (summarized):

- Add a `Comment` SQL table (`id`, `task_id` FK, `author_id` FK to a
  `User` table, `body`, `created_at`), with an ORM model.
- Add a `User` table and authentication (JWT or session-based) so
  comments can be attributed to a real author.
- New REST resource: `POST /tasks/{id}/comments`,
  `GET /tasks/{id}/comments` (paginated), `DELETE /comments/{id}`
  (author- or admin-only).
- Add authorization checks: only the comment's author or a task's
  assignee/admin can delete a comment.
- Add pagination and sorting (`?page=`, `?sort=`) for comment lists
  expected to grow large.
- Add a notification hook so the task's assignee is notified on a new
  comment.

## Prompt B — repo-grounded

Same request, but given the actual `app/models.py`, `app/storage.py`,
`app/main.py`, `app/business_rules.py`, and `CLAUDE.md`/`AGENTS.md`
first, with an explicit instruction to work within this project's
existing constraints (no database, no user accounts, in-memory dict
storage, single-file frontend).

Resulting plan (summarized):

- No `Comment` table or ORM — comments would live as a
  `comments: list[Comment]` field directly on `TaskResponse`, the same
  pattern already used for `tags: list[str]`, stored in the same
  in-memory dict entry (no new storage layer).
- No `author_id`/`User` table — since there is no user model anywhere
  in the project (assignee is a free-text `Optional[str]`, not a
  foreign key), a comment's author would be a free-text field the same
  way, with the same lack of identity verification the rest of the app
  already has.
- New endpoints follow the existing route style exactly:
  `POST /tasks/{id}/comments` and `GET /tasks/{id}/comments`, using
  `storage.get_task_by_id`/`update_task` rather than a new persistence
  mechanism.
- A new `Comment` Pydantic model (`author: Optional[str]`, `body: str`,
  `created_at: datetime`) validated the same way `TaskCreate` validates
  `tags` — a `field_validator` trimming whitespace and rejecting blank
  bodies, with a length cap mirroring `MAX_TAG_LENGTH`.
- No pagination — the existing project has no pagination anywhere
  (`GET /tasks` returns the full list), so adding it only for comments
  would be inconsistent with the rest of the API, not a natural
  extension of it.
- No notifications — there is no notification mechanism, email
  service, or background task runner anywhere in this project; adding
  one would be its own significant feature, not part of "add
  comments".
- Explicitly flags the same unbounded-growth risk already logged in
  `docs/security-review.md` (finding #2 / M1): an unbounded
  `comments` list per task has the identical memory-growth shape as
  the unbounded task dict, and should be covered by the same future
  backlog item rather than treated as a new, separate risk.

## Comparison and critique

| Dimension | Prompt A (generic) | Prompt B (repo-grounded) |
|---|---|---|
| Storage | Invents a new persistence layer (SQL + ORM) this project doesn't have | Reuses the existing in-memory dict, zero new infrastructure |
| Auth | Invents a `User` table and authentication this project explicitly doesn't have | Correctly matches the existing no-auth, free-text-`assignee` pattern |
| API shape | Adds pagination/sorting conventions absent from every other endpoint | Matches the existing unpaginated, filter-via-query-param style |
| Scope | Bundles in notifications, a feature with no existing analog anywhere in the app | Stays inside "add comments", nothing else |
| Risk framing | Treats comments as a fresh design with fresh risks | Correctly identifies it as the same unbounded-growth risk already logged for tasks, not a new one |

Prompt A is not "wrong" in a vacuum — it's a reasonable comments
feature for a typical multi-user SaaS app. It is wrong **for this
repo**, because it silently assumes infrastructure (a database, user
accounts, notifications) that a two-sentence prompt can't know doesn't
exist here. Prompt B produced a plan that could plausibly be
implemented in an afternoon, using only patterns the codebase already
has; Prompt A's plan would require first building three subsystems
(auth, a database layer, notifications) that are out of scope by the
project's own `AGENTS.md`/`CLAUDE.md` do-not rules, before a single
comment could be stored.

**Takeaway for this project's governance rules** (see
`docs/governance-worksheet.md`): a feature-planning prompt is only as
good as the context it's given. The fix isn't a smarter prompt in the
abstract — it's making sure the repo's own memory files (`AGENTS.md`,
`CLAUDE.md`) are handed to the AI before asking it to plan anything,
exactly as Prompt B did and Prompt A didn't.
