# Mini ADR — Due dates + overdue filter, and Tags/labels

Status: Accepted
Context: Mid-course project extending the Module 1-3 Task Tracker (in-memory
FastAPI backend, no DB/ORM — see the Module 1 ADR) with two small
end-to-end features.

## Decision 1: Due dates + overdue filter

`due_date` is a stored, **optional `date`** field (ISO 8601, no
time-of-day) on `TaskCreate`/`TaskUpdate`/`TaskResponse`. `is_overdue` is
**not stored** — it's a computed field (Pydantic `@computed_field`) derived
at read time from `due_date` and `status`: overdue means `due_date` is
before today AND `status != Done`. `GET /tasks` accepts an optional
`overdue` boolean query filter built on top of that computed value.

**AI-suggested alternatives that were rejected:**

- *Store `is_overdue` as a plain boolean, set once when the task is created
  or patched.* Rejected: it would only be correct at the moment it was
  written and would silently go stale as real time passed without the task
  being touched — a correctness bug waiting to happen, and it duplicates
  information that's fully derivable from data already on the task.
- *Use a full `datetime` with time-of-day for `due_date`.* Rejected as
  unnecessary complexity/out of scope — nothing in this course project
  needs "due at 3pm" precision, and a plain date keeps both the Pydantic
  validation and the `<input type="date">` frontend mapping simple.
- *Run a scheduled background job to flip a stored overdue flag at
  midnight.* Rejected as significant overengineering for an in-memory,
  single-process, no-persistence app with no background-job
  infrastructure; it would also contradict the Module 1 ADR's explicit
  preference for the simplest storage approach that satisfies the
  requirements.

## Decision 2: Tags / labels

`tags` is a stored, validated **`list[str]`** on
`TaskCreate`/`TaskUpdate`/`TaskResponse`. Each tag is trimmed, blank tags
are rejected (`422`), tags are de-duplicated case-insensitively (keeping
the first casing seen), and a task is capped at 10 tags of up to 30
characters each. `GET /tasks` accepts an optional `tag` query filter that
does a case-insensitive exact match against a task's tag list. The
frontend still exposes tags as a single comma-separated text input in the
modal and splits it into a list client-side before sending JSON, so the
data-entry experience matches what the assignment describes even though
the storage shape is a list.

**AI-suggested alternatives that were rejected:**

- *Store tags as a single normalized comma-separated string* (the literal
  reading of the assignment's "list **or** normalized comma-separated
  field" wording). Rejected in favor of a validated list: a raw string
  pushes parsing and validation onto every call site that reads tags, and
  makes "reject a blank tag" / "cap at N tags" awkward to enforce
  consistently. A list keeps validation in one place (a single Pydantic
  field validator).
- *Add a separate `Tag` entity with its own id (a small tag "table").*
  Rejected as out of scope — the project has no relational storage (Module
  1 ADR: in-memory dict, no DB/ORM), and a full tag entity is unnecessary
  complexity for a course-scale feature that only needs exact-match
  filtering.
- *Fuzzy/substring tag filtering* (e.g. `tag=bug` also matching `debug`).
  Rejected in favor of exact case-insensitive matching — fuzzy matching
  wasn't requested, adds ambiguous results, and exact match is easy to
  write clear tests for.

## Consequences

- Both features add fields to the same three Pydantic models and two query
  parameters to `GET /tasks`; no changes were needed to storage's
  dict-based persistence model or to the status-transition business rules.
- `is_overdue` being computed means it can never disagree with `due_date`/
  `status`, at the cost of being recomputed on every serialization (cheap,
  given in-memory storage and course-scale data volumes).
- Because tags are stored as a list, any future feature wanting a raw
  comma-separated representation (e.g. a CSV export) would need its own
  join step — an accepted, minor limitation for now.
