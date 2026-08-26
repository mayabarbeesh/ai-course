# Prompt Log — Mid-Course Project

**How this session worked:** Maya delegated implementation of the two
chosen features to the AI assistant in one working session (after
selecting "Due dates + overdue filter" and "Tags/labels" from the
assignment's feature list). Within that session, the work was broken into
the smaller, single-purpose prompts below — one task per prompt, matching
the "one task per prompt" habit built up across Modules 1-3 — rather than
one giant "build both features" request. Each entry is the actual prompt
used to drive that step, the AI's output, and whether it was accepted,
edited, or rejected.

## Feature 1: Due dates + overdue filter

**Prompt 1 — model design**
> Add an optional `due_date` field (date, ISO format) to `TaskCreate`,
> `TaskUpdate`, and `TaskResponse` in app/models.py, and add a computed
> `is_overdue` boolean to `TaskResponse` that's True only when `due_date`
> is in the past and status isn't Done. Keep the existing
> `extra="forbid"` config and title validator untouched.

AI output: added `due_date: Optional[date] = None` to the three models and
an `is_overdue` `@computed_field` property comparing `due_date` to
`date.today()` and checking `status != DONE`.
**Outcome: accepted as-is.**

**Prompt 2 — storage + filter**
> Update app/storage.py's `get_all_tasks` to accept an optional
> `overdue: bool` and filter on `task.is_overdue`, keeping the existing
> status/priority filters working exactly as before.

AI output: added `overdue: Optional[bool] = None` and one filter line
comparing `task.is_overdue == overdue`.
**Outcome: accepted**, then checked with a manual logic smoke test (see
verification.md) since a live FastAPI/pytest run wasn't possible in the
assistant's own sandbox.

**Prompt 3 — weak vs. strong rewrite**

*Weak:* "add overdue filtering to the API"
This is too vague — it doesn't say which endpoint, what the query
parameter should be named, or how "overdue" should be computed. Left
alone, this phrasing risks a second, duplicate date comparison living in
main.py instead of reusing the one already on `TaskResponse`.

*Strong:* "Add an `overdue: bool | None = None` query parameter to
`GET /tasks` in app/main.py, and pass it through to
`storage.get_all_tasks`. Overdue must reuse the existing `is_overdue`
computed field on TaskResponse — don't reimplement the date comparison in
main.py."
This produced exactly the intended one-line passthrough with no duplicated
logic.
**Outcome: strong version used; accepted with no edits.**

**Prompt 4 — frontend**
> In frontend/index.html, add a due date input to the create/edit modal,
> show a due-date pill on each card that's styled differently when the
> task is overdue, and add a "Show overdue only" checkbox above the board
> that filters the already-loaded task list client-side.

AI output: added the `<input type="date">` field, a `buildCardDueBadge`
helper, `.card-due[data-overdue="true"]` CSS, and an
`applyFilters`/`refreshBoardView` pair wired to the checkbox.
**Outcome: accepted, with one follow-up edit.** Reviewing the change
surfaced a pre-existing bug: the edit modal always re-sends the task's
current status on save, which trips the backend's same-status transition
rejection (422) — so saving a due date on an existing task would have
failed. Fixed by only including `status` in the PATCH body when the
dropdown value actually changed from what the task had when the modal
opened. (Not a new feature — a correctness fix needed to make the new
feature usable through the UI. See reflection.md.)

## Feature 2: Tags / labels

**Prompt 1 — model design**
> Add a `tags` field to TaskCreate/TaskUpdate/TaskResponse in
> app/models.py as `list[str]`. Validate: trim whitespace, reject blank
> tags, de-duplicate case-insensitively, cap at 10 tags of 30 characters
> each.

AI output: added `tags: list[str] = []` plus a shared `_normalize_tags`
helper used by a `field_validator` on both the create and update models.
**Outcome: accepted as-is.**

**Prompt 2 — storage + filter**
> Add a tag query filter to `GET /tasks` (case-insensitive exact match
> against a task's tag list), following the same pattern as the overdue
> filter.

AI output: added `tag: Optional[str] = None` to `get_all_tasks` with a
case-insensitive membership check.
**Outcome: accepted.**

**Prompt 3 — weak vs. strong rewrite**

*Weak:* "let users tag their tasks"
Too open-ended — it doesn't specify the storage shape (string vs. list),
validation rules, or de-duplication. Taken literally against the
assignment brief's "list **or** normalized comma-separated field" wording,
this phrasing would naturally lead to a raw comma-separated string, which
turns out to be harder to validate consistently (see mini-adr.md).

*Strong:* "Store tags as a validated `list[str]` on the Task models (not a
raw comma-separated string), with a shared normalization helper: trim,
reject blank, case-insensitive de-dupe, max 10 tags / 30 chars. The
frontend can still collect tags as one comma-separated text input and
split it into a list before sending JSON."
This produced the reusable `_normalize_tags` helper shared by both
validators instead of duplicated validation logic.
**Outcome: strong version used; accepted with no edits.**

**Prompt 4 — frontend**
> In frontend/index.html, add a tags text input (comma-separated) to the
> modal, render each tag as a small chip on its card, and add a tag text
> filter above the board that matches tasks containing that substring in
> any tag, applied client-side alongside the overdue filter.

AI output: added the tags input, a `buildCardTags` chip renderer, `.card-tag`
styling, and extended `applyFilters` to also filter by tag substring.
**Outcome: accepted as-is.**
