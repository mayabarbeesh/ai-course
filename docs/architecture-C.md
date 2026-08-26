# Context Strategy C — Memory File + Full Source

**Prompt given to the AI:** the same request, plus `AGENTS.md` AND the
actual contents of `app/main.py`, `app/models.py`, `app/storage.py`,
and `app/business_rules.py`.

## What the AI produced (summarized)

Everything from Strategy B, plus the exact implementation details that
were missing there: the `filters: list[Callable[[TaskResponse], bool]]`
predicate-list pattern in `storage.get_all_tasks` (each active filter
appends a lambda; the final list comprehension applies `all(f(task)
for f in filters)`); the exact `@computed_field @property` decorator
pair used for `is_overdue`; the precise field-by-field validation gaps
that later fed `docs/security-review.md` (no length cap on
`description`/`assignee`, unlike `title`/`tags`); and the exact
`ConfigDict(extra="forbid")` behavior on all three task models.

## Accuracy check against the real project

Every claim traced directly back to a specific line the AI was given
verbatim — there is nothing to "verify" beyond confirming the AI
didn't misquote its own input, which it didn't. This is the only
strategy of the three where the AI's answer and the ground truth are
drawn from the identical source rather than inferred or summarized.

## Cost observed

Roughly 4x the input length of Strategy B (four full source files vs.
one summary document), and the response took noticeably longer to
produce and to read. For a question `AGENTS.md` already answers (the
allowed status transitions, the tag limits), this strategy spent much
more context to arrive at the same correct answer Strategy B gave more
cheaply.

## Takeaway

Highest accuracy and the only strategy that surfaces implementation
details below the memory file's level of resolution — but at real
cost, and that cost is wasted whenever the question was already
answerable from the memory file alone. This strategy earns its cost
specifically for tasks like a security review or a line-level code
review, where the exact implementation (not just its documented
behavior) is what's being evaluated.
