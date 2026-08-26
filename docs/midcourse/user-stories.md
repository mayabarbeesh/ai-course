# User Stories — Mid-Course Project

Two features added on top of the Module 1-3 Task Tracker: **due dates + overdue
filter**, and **tags/labels**.

## Feature 1: Due dates + overdue filter

1. As a task owner, I want to set an optional due date when creating a task,
   so I know when it needs to be finished.
   **Acceptance criteria:** `POST /tasks` accepts `due_date` as an ISO date
   (`YYYY-MM-DD`); an invalid format returns `422`; omitting it leaves
   `due_date` as `null`.

2. As a task owner, I want to change a task's due date later, so I can adjust
   plans without recreating the task.
   **Acceptance criteria:** `PATCH /tasks/{id}` accepts `due_date`; a valid
   new date updates it; every other field is left untouched.

3. As a task owner, I want tasks that are past their due date and not yet
   Done to be clearly flagged as overdue, so I don't lose track of late work.
   **Acceptance criteria:** every task response includes `is_overdue`; it is
   `true` only when `due_date` is before today AND `status` is not `Done`; a
   `Done` task past its due date is never flagged overdue.

4. As a task owner, I want to filter the task list down to just overdue
   tasks, so I can triage what's late first.
   **Acceptance criteria:** `GET /tasks?overdue=true` returns only tasks
   whose `is_overdue` is `true`.

5. As a task owner, I want to see the due date and an overdue indicator
   directly on each card, so I don't have to open a task to know it's late.
   **Acceptance criteria:** cards with a due date show it; overdue ones are
   visually distinct from on-time ones.

**AI assumption corrected (this feature):**
- First pass modeled `is_overdue` as a plain stored field, set once at
  create/patch time. That's wrong: a task can *become* overdue purely
  because time passed, without anyone editing it, so a stored flag would go
  stale. Corrected it to a computed property (`@computed_field` on
  `TaskResponse`) derived from `due_date` + `status` at read time, so it's
  always accurate.
- Second pass defaulted `due_date` to a full `datetime` (with time-of-day).
  Corrected to a plain `date`, since nothing in this project needs
  time-of-day precision and it keeps the frontend `<input type="date">`
  mapping trivial.

## Feature 2: Tags / labels

1. As a task owner, I want to add one or more tags to a task, so I can
   categorize it (e.g. "bug", "backend").
   **Acceptance criteria:** `POST /tasks` accepts `tags` as a list of
   strings; a blank/whitespace-only tag is rejected with `422`.

2. As a task owner, I want duplicate or excessive tags handled sensibly, so
   my tag list stays clean.
   **Acceptance criteria:** tags are trimmed and de-duplicated
   case-insensitively; more than 10 tags on one task is rejected with `422`.

3. As a task owner, I want to update a task's tags without touching its
   other fields, so tagging is a lightweight, independent action.
   **Acceptance criteria:** `PATCH /tasks/{id}` with only `tags` in the body
   changes tags and leaves title/status/priority/assignee/due_date
   untouched.

4. As a task owner, I want to filter the board by tag, so I can see all
   tasks related to one area of work.
   **Acceptance criteria:** `GET /tasks?tag=bug` returns only tasks that
   carry that tag (case-insensitive).

5. As a task owner, I want tags displayed clearly on each card, so I can
   scan the board by category at a glance.
   **Acceptance criteria:** each tag renders as a small chip on its card; a
   task with no tags shows no chip row.

**AI assumption corrected (this feature):**
- First pass followed the assignment's literal wording of "tags as a list
  or **normalized comma-separated field**" and stored tags as a raw
  comma-separated string on the backend. Corrected to a validated
  `list[str]` field instead, because a raw string pushes parsing/validation
  onto every read site and makes "reject blank tag" / "max tag count" hard
  to enforce consistently. The frontend still accepts a single
  comma-separated text input and splits it client-side before sending JSON,
  so the UX described by the assignment is preserved.
- First pass didn't de-duplicate tags, so "bug" and "Bug" would have shown
  as two separate chips on the same card. Corrected by de-duping
  case-insensitively while preserving the casing of the first occurrence.
