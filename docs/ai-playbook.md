# My AI Playbook — Task Tracker

One page, built from what actually happened building this project, not
from generic AI-safety advice. Originally written in Module 5, revised
here after finishing the final project.

## When I reach for AI first

- Scaffolding a new model/route/function that follows a pattern already
  in the codebase (a new field with validation shaped like `title` or
  `tags`).
- Writing docstrings for code I already understand myself.
- A first-pass code review or security review of a diff — cheap to get,
  as long as I grade every comment before acting on any of it.
- Drafting CI/Docker config against a known checklist (I still check it
  against the checklist myself afterward).
- Explaining or planning against a project once it has an
  `AGENTS.md`/`CLAUDE.md` — `docs/architecture.md` is the proof this
  actually matters: the same question with no context got every
  specific claim about this project wrong.

## When I do not reach for AI first

- Anything involving a real credential. I type those into the terminal
  directly — this project had one real incident (a GitHub token pasted
  into chat) that I'm not repeating.
- Deciding whether a review comment or security finding is actually
  true. I open the file myself first; the AI's read is one input, not
  the verdict — two AI outputs in this project were wrong (a docstring,
  a security finding) and both were caught this way.
- Debugging something specific to an unusual environment — a
  restricted sandbox's git-checkout behavior needed tracing by hand,
  not generic git advice.

## My non-negotiables

- Never paste secrets, tokens, or `.env` contents into an AI chat, for
  any reason, including "just to show the error."
- Never merge AI-written code without running the real test suite
  against it.
- Never accept an AI review or security finding without opening the
  actual file it's about.
- Never let AI-suggested changes touch `app/`/`frontend/`/`tests/`
  beyond what the current assignment's scope actually allows.

## My review rules

- Run the real thing before trusting the described thing: tests,
  `curl`, `docker exec` — not a summary of what they'd probably show.
- Grade every AI review/security comment individually (Useful/Noise/
  Wrong, or Valid/False Positive/Noise) — never accept a list as a
  batch.
- Trace at least one specific, checkable claim per document back to the
  line of code or test that proves it, not just to another AI response.

## What I am still figuring out

- How much repo context is "enough" before asking AI to plan a feature
  — the memory-file-only strategy was right most of the time in
  `docs/architecture.md`, but I don't yet have a rule for when it
  stops being enough.
- Whether to keep one repo per module or one continuous repo — I split
  them to protect an already-graded submission, but the final project's
  own instructions assumed a single continuous repo, which cost me an
  extra decision at the end I hadn't planned for.

## Decision Card

| Situation | Rule |
|---|---|
| New feature | Hand over the actual repo memory file first; check whether the resulting plan assumes infrastructure the project doesn't have |
| Code review | Grade every comment individually; never batch-accept a list |
| Debugging | Verify the AI's diagnosis against the real file/behavior before applying its fix |
| Infrastructure (CI/Docker) | Check the config against a known red-flag list before the first real run |
| Never paste | Credentials, tokens, `.env` contents — no exceptions |
| One rule | If I can't explain why a line is correct myself, I don't ship it |
