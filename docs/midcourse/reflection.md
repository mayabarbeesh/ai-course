# Reflection — Mid-Course Project

For this mid-course project I used Claude as an AI pair-programmer for the
full loop: designing the `due_date`/`is_overdue` and `tags` data model,
writing the FastAPI/Pydantic validation, extending the storage filters,
updating the vanilla-JS frontend, writing the new pytest tests, and
drafting this documentation. I directed it feature-by-feature with
specific prompts (see prompt-log.md) rather than one open-ended "add both
features" request, which kept each change small enough to actually
review.

**One helpful moment:** asking for the tag validation as a single shared
`_normalize_tags` helper, reused by both `TaskCreate` and `TaskUpdate`'s
field validators, instead of duplicating the trim/blank-check/de-dupe/cap
logic in two places. That's a pattern I might not have reached for on the
first pass, and it made the "reject a blank tag" and "cap at 10 tags"
checks trivially consistent between create and update instead of two
slightly-different implementations to keep in sync.

**One slowdown moment:** the assistant's own sandbox had no network
access, so it couldn't actually run pytest against the real FastAPI app to
confirm the new tests pass — it had to fall back to importing
`app.models`/`app.storage` directly and asserting on the same logic pytest
would exercise, which is a real but incomplete substitute (see
verification.md). That meant an extra manual step is still owed before
submission: actually running `pytest` in a real environment to get a
genuine pass/fail count, rather than trusting the sandbox-level checks
alone.

**One moment where reviewing the output changed the result:** while
wiring up the due-date field in the edit modal, tracing through what the
form would actually send on save surfaced that the existing (Module 3)
submit handler always resends a task's current status on every save,
including edits that don't touch status at all. Combined with the
backend's same-status-transition rejection (422), that meant saving a due
date or tags on an *existing* task would have silently failed the moment
someone tried it in the browser. That wasn't something either feature's
spec called for fixing — it only surfaced from reviewing the generated
code against the actual UI flow, not just against the endpoint spec. The
fix (only include `status` in the PATCH body when the dropdown value
actually changed from what was loaded) is now part of the
`mid-course-project` branch and documented in the prompt log rather than
left as a silent side effect.

Overall the two features stayed within the assignment's scope — no bulk
operations, saved views, or extra frontend polish — and the main lesson
was that reviewing generated code against the real UI flow, not just the
written spec, is what catches bugs like the status-resend issue before a
user finds them.
