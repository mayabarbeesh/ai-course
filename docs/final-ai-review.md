# Final AI Review and Ownership Evidence

## AGENTS.md guardrails

- Repo-specific stack and commands included: **yes** — `AGENTS.md`
  states the actual stack (Python 3.11+/FastAPI/Pydantic v2, no
  database), and the exact run/test/Docker commands for this project.
- Docs-first/read-first guardrail included: **yes** — `AGENTS.md`
  explicitly instructs reading its relevant section AND the actual
  source file before making a claim, rather than trusting the memory
  file's summary or a generic prior. See `docs/architecture.md` for the
  evidence behind why this rule exists (a zero-context prompt got this
  project's architecture completely wrong).
- Unexpected app/frontend edits rule included: **yes** — `AGENTS.md`'s
  "Do-not rules" section states plainly that `app/`, `frontend/`, and
  `tests/` are not to be modified this module/final-project, and that
  any such change must be explained in this file.

## AI code review mini-log

Diff reviewed: commit `52e7849` ("Add due dates/overdue filter and
tags/labels features"), the real mid-course feature diff, reviewed by
an AI assistant during Module 4.

| AI comment | Grade | Reason |
|---|---|---|
| Backend `GET /tasks?tag=` does exact tag match, but the frontend's client-side filter did substring match — the same "tag filter" behaved inconsistently between the two | Useful | Real inconsistency, confirmed by reading both `app/storage.py` and the old frontend filter code side by side |
| `tags: list[str] = []` on `TaskCreate` is "the classic Python mutable-default-argument bug" | Wrong | Disproven by testing directly: instantiated two `TaskCreate()` objects and confirmed their `.tags` lists are distinct objects — Pydantic v2 deep-copies mutable field defaults per instance, unlike a plain Python function default |
| `editingOriginalStatus` in the frontend "never resets on Cancel, so a stale status could leak into the next edit" | Wrong | Disproven by re-reading `openModal()`: it unconditionally sets `editingOriginalStatus` on every open, create or edit, so there is no code path where a stale value survives |
| Pre-refactor sequential if-block filtering in `get_all_tasks` was verbose | Noise | True but not actionable — style opinion on code that was refactored to the predicate-list pattern anyway, not a defect |

## AI security mini-review

Reusing `docs/security-review.md` (this project's dedicated Module 5
security review), re-graded here against that template's Valid /
False Positive / Noise scale.

| Finding | File evidence | Grade | Reason | Next action |
|---|---|---|---|---|
| `description` field has no max length, unlike `title` (200 chars) and `tags` (30 chars each) | `app/models.py`, `TaskCreate.description` has no `field_validator` | Valid | Confirmed by reading the model directly — no length constraint exists | Logged as backlog item #1 in `docs/security-review.md`; not fixed this module (out of scope for docs-only work) |
| Dependencies in `requirements.txt` are unpinned | `requirements.txt` | False Positive | Checked the actual file — every dependency is pinned to an exact version (`fastapi==0.141.1`, etc.) | None — finding was wrong, closed |
| `.env.example` is committed but empty, suggesting an undocumented secret elsewhere | `.env.example`, whole-repo scan | Noise | No actual secret found anywhere in the repo; the file being empty is a minor doc gap, not evidence of a hidden secret | None |

## Manual security check

Ran a check the AI list above did not itself perform: after building
and running the real Docker image for this final submission (see
`docs/release-evidence.md`), I ran `docker exec tt-final ls -la /app`
against the actual live container myself, rather than trusting the
Dockerfile's `COPY app/ ./app/` line alone. This confirmed the running
container really does contain only the `app/` code — no `.env`,
`tests/`, `frontend/`, or `docs/` — closing the loop between what the
Dockerfile says it does and what the container actually contains.

## One AI output I rejected or corrected

An AI-generated security finding claimed this project's dependencies
were unpinned and therefore exposed to unnoticed vulnerable version
upgrades. I rejected this outright after opening `requirements.txt`
directly: every dependency is pinned to an exact version, with a
comment noting when the pins were set. The finding was generated from
a generic "check for `==`" heuristic without the AI actually reading
the file's real content, and it did not survive a 10-second manual
check.

## Three AI usage rules

1. **Never paste:** credentials, tokens, `.env` contents, or real
   personal/customer data into an AI chat — this project had one real
   incident (a GitHub Personal Access Token pasted into chat mid-course)
   that was caught and required immediate revocation, not repeated.
2. **Always verify:** any AI-generated claim specific enough to check —
   a status code, a default value, a "this is pinned/unpinned" claim —
   against the actual file, command, or test result before it goes into
   a doc or a decision. Two AI outputs in this project (a docstring and
   a security finding) were wrong and only caught this way.
3. **Record AI contributions by:** logging every AI-touched file and
   its verification method in `docs/ai-usage.md`, so the trail from
   "AI suggested this" to "this is why it was trusted" is traceable
   later, not just at review time.

## Ownership statement

I am comfortable submitting this repository as my own work because
every feature, docstring, and config file that AI helped draft was
checked against something real before I accepted it — a passing test
suite, a live `curl` response, a running Docker container, or a direct
re-read of the source code it described. My own review passes caught
the AI being wrong twice in this project (an incorrect docstring claim
about duplicate tags, and a false "unpinned dependencies" security
finding), and I fixed both rather than taking the AI's word for it. The
one real mistake in this project's history was mine, not the AI's — I
pasted a live GitHub token into a chat window mid-course — and I
handled it by revoking it and changing how I share things with AI
tools going forward, not by leaving it out of this review. I understand
every business rule, every route, and every config choice in this repo
well enough to explain it to a teammate, and nothing here shipped
because an AI said so without me checking it first.
