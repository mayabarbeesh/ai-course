# AI Usage Log — Task Tracker

Module 5 deliverable: what has actually been shared with and received
from AI tools across this project, with a risk level for each, plus a
line-by-line trace of one accepted AI-written code block.

## 1. Shared with AI tools

| # | What was shared | Tool | Risk level | Notes |
|---|---|---|---|---|
| 1 | Full source code (`app/`, `frontend/`, `tests/`) | Claude (this session) | Low | Course project, no real user data, no secrets in the code itself. |
| 2 | Course lecture PDFs (Modules 1–5) | Claude (this session) | Low | Course materials, not sensitive. |
| 3 | Real local `pytest` output, terminal command output, error tracebacks | Claude (this session) | Low | Output only, no credentials embedded. |
| 4 | **A real GitHub Personal Access Token, pasted in plaintext into the chat** as part of a pasted `git push https://user:TOKEN@github.com/...` command | Claude (this session) | **High** | Security incident, not a hypothetical. The token had `repo` scope. Flagged immediately in-session with an instruction to revoke it at github.com/settings/tokens; type/paste credentials directly into the terminal prompt going forward, never into chat. Whether it was revoked is not independently confirmed by this log — that step is on the human, not the AI tool. |

## 2. Received from AI tools

| # | What was received | Risk level | Verification before trusting it |
|---|---|---|---|
| 1 | Backend code (models, storage, business rules) for due-dates/tags features | Low | 29 pytest tests, run for real by the human, all passing (`29 passed, 3 warnings`) |
| 2 | Frontend UI code (due-date/tag UI, overdue pill, filters) | Low | Manually run in a real browser against the real backend by the human |
| 3 | `CLAUDE.md` / `AGENTS.md` project-memory files | Low | Spot-checked two factual claims (status transitions, filter params) against the real code — both matched |
| 4 | GitHub Actions CI workflow (`.github/workflows/ci.yml`) | Medium | Checked against a "reject these immediately" red-flag list (no `continue-on-error`, no `|| true`, pinned Python version, real triggers) before ever being run for real |
| 5 | Dockerfile / `.dockerignore` | Medium | Reviewed for non-root user, secret exclusion, and minimal build context; actual `docker build`/`docker exec whoami` run pending on the human's machine |
| 6 | Docstrings added to every function in `app/` | **Medium — one confirmed error** | One docstring claimed a duplicate tag causes a 422 error. This was **false**: tracing `_normalize_tags` in `app/models.py` shows duplicates are silently de-duplicated, not rejected. Caught by manually re-reading the function against the docstring's claim, not by running code. Corrected before merge. See `docs/module4-verification.md`. |
| 7 | AI-generated code-review comments on a real diff (Module 4 triage) | Medium — 2 of 5 wrong | Two of five AI review comments were confirmed **false** by direct testing: (a) a claimed "mutable default" bug in Pydantic — disproven by instantiating two models and comparing `id()` of their `.tags` lists; (b) a claimed stale-state bug in the frontend modal — disproven by re-reading `openModal()`, which unconditionally resets the field on every open. |

## 3. Line-by-line trace: one accepted AI-written code block

Block: `_normalize_tags()` in `app/models.py`, written by AI during the
mid-course project and accepted into the merged code.

```python
def _normalize_tags(value: list[str]) -> list[str]:
    cleaned: list[str] = []
    seen: set[str] = set()
    for raw in value:
        stripped = raw.strip()                          # (1)
        if not stripped:                                 # (2)
            raise ValueError("tags must not be blank")
        if len(stripped) > MAX_TAG_LENGTH:                # (3)
            raise ValueError(f"each tag must be {MAX_TAG_LENGTH} characters or fewer")
        key = stripped.lower()                            # (4)
        if key not in seen:                               # (5)
            seen.add(key)
            cleaned.append(stripped)
    if len(cleaned) > MAX_TAGS:                           # (6)
        raise ValueError(f"a task may have at most {MAX_TAGS} tags")
    return cleaned
```

| Line(s) | What it does | How it was verified |
|---|---|---|
| (1) | Trims leading/trailing whitespace from each tag | Covered by a test asserting `"  urgent  "` is stored as `"urgent"` |
| (2) | Rejects a tag that is blank after trimming | Covered by a test asserting an all-whitespace tag returns 422 |
| (3) | Rejects any tag over `MAX_TAG_LENGTH` (30) characters | Covered by a test with a 31-character tag returning 422, and a 30-character tag succeeding (boundary case) |
| (4)–(5) | De-duplicates tags case-insensitively, keeping the first-seen casing | Covered by a test asserting `["Urgent", "urgent"]` is stored as `["Urgent"]` — this is also the exact behavior the wrong docstring (section 2, row 6) initially misdescribed as an error case instead |
| (6) | Caps the total tag count at `MAX_TAGS` (10) | Covered by a test with 11 tags returning 422, and exactly 10 succeeding (boundary case) |

Every line in this block maps to a specific passing test in
`tests/test_tasks.py` — nothing here was accepted on the AI's assertion
alone; it was accepted because the human ran the test suite and it
passed, and because the behavior was independently re-derived when the
duplicate-tag docstring error (section 2, row 6) forced a re-read of
this exact function.
