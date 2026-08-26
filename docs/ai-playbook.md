# My AI Playbook — Task Tracker course project

A one-page personal playbook, built from what actually happened across
five modules of building this project with AI assistance — not from
generic best-practice advice. Every rule below cites the real incident
it came from.

## What worked

- **Giving the AI a repo-memory file (`CLAUDE.md`/`AGENTS.md`) before
  asking it to plan or explain anything.** Confirmed by
  `docs/architecture.md`: with no context, the AI got every specific
  claim about this project wrong; with just the memory file, it got
  everything right.
- **Running the real test suite instead of trusting a description of
  what the code does.** The mid-course project's 29 tests, run for
  real, are what actually confirmed the due-dates/tags features worked
  — not the AI's summary of them.
- **Treating AI-generated code review comments as a list to verify,
  not a list to trust.** 2 of 5 comments on one real diff were
  confirmed wrong by direct testing (a Pydantic mutable-default claim,
  a frontend stale-state claim) — see `docs/module4-verification.md`.
- **Re-reading a specific, checkable claim against its source before
  believing it**, even a small one. A docstring's claim that duplicate
  tags cause a 422 was false — `_normalize_tags` actually de-duplicates
  them — caught by reading the function, not by re-asking the AI.

## What went wrong, and the fix

- **A real GitHub token got pasted into the AI chat.** Once shared, a
  secret has to be treated as compromised — revoke/rotate it, don't
  wait to see if it still works. Fix going forward: type/paste
  credentials directly into the terminal, never into a chat, even to
  show an error message. (`docs/ai-usage.md`, `docs/governance-worksheet.md`)
- **An AI security finding ("dependencies are unpinned") was simply
  wrong** — `requirements.txt` was pinned exactly. Fix: never add a
  finding to a backlog without opening the actual file it's about.
  (`docs/security-review.md`)
- **A generic, no-context prompt for a new feature (comments) invented
  infrastructure this project doesn't have** (a database, user
  accounts, notifications). Fix: hand over the repo's actual
  constraints before asking for a feature plan, not after reviewing
  one. (`docs/decisions/comments-feature-plan.md`)
- **An environment-specific bug (a restricted shell that can't delete
  files) silently broke `git checkout`'s ability to update tracked
  file content**, even though `git status` looked clean. Fix: when a
  tool behaves unexpectedly in a way that doesn't match its normal
  documented behavior, verify the actual on-disk result (`git diff`,
  reading the file) rather than trusting the command's exit code or a
  clean-looking status.

## Decision Card

Quick reference for "should I trust this AI output as-is?"

| If the AI just gave you... | Then... |
|---|---|
| A specific, checkable factual claim (a status code, a default value, a library's pinned-ness) | Open the actual file/run the actual command before it goes anywhere near a doc or a decision |
| A code change | Run the real test suite against it — a described behavior is not a verified one |
| A code review or security finding | Run it through Confirmed / Overstated / Wrong / Noise before acting on any of it |
| A plan for a new feature | Check whether it assumed infrastructure (DB, auth, a service) this project doesn't actually have |
| A request to share something with it | Stop if it's a credential, secret, or real personal data — never paste it into the chat, no exceptions for "just this once" |
| A command that "succeeded" but the result looks wrong | Trust the actual file/output over the tool's reported success — environment quirks can make a tool lie about its own result |

See also: `AGENTS.md` (repo memory), `docs/governance-worksheet.md`
(team rules), `docs/security-review.md` and
`docs/module4-verification.md` (worked examples of the verification
habits above).
