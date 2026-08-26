# AI Governance Worksheet — Task Tracker

Module 5 deliverable: concrete rules for using AI tools on this
project, derived directly from what actually happened while building
it (see `docs/ai-usage.md` for the underlying log).

## What the log actually shows

- Every code contribution from an AI tool that shipped was verified
  against something real before being trusted: a real test run, a
  real manual browser check, or a direct re-read of the source it
  claimed to describe — never accepted on the AI's word alone.
- Two categories of AI output were wrong at least once each: a
  docstring claim (duplicate tags) and code-review comments (2 of 5
  wrong on a single diff). Both were catchable, and were caught,
  by verifying against the actual code/behavior rather than by
  re-asking the AI to check its own work.
- The one actual incident in this project's history was not a code
  defect — it was a human pasting a live credential into an AI chat.
  That is the highest-risk category this worksheet has real evidence
  for, and the rules below weight it accordingly.

## Risk categories (for future work shared with AI tools)

| Category | Examples from this project | Rule |
|---|---|---|
| Never share | Passwords, tokens, API keys, `.env` contents, private keys | Type/paste directly into the terminal or a secrets manager — never into an AI chat, even to "show the error". If a secret is ever pasted into a chat by accident, treat it as compromised immediately: revoke/rotate it before doing anything else, don't wait to see if it "still works". |
| Share with care | Real error output/tracebacks, terminal output, `.pdf`/course material | Fine to share, but scan for anything that got copy-pasted alongside it (e.g. a token embedded in a URL inside a pasted command) before sending. |
| Safe to share | Source code with no secrets, test output, public course material | No special handling needed for this project (no user data exists — see the in-memory, no-accounts design). |

## Verification rules by output type

- **Code (functions, endpoints, models):** never merge without running
  the real test suite against it. A passing AI-reported "logic smoke
  test" without pytest/httpx installed is not sufficient on its own —
  it's a stand-in for when the real test runner genuinely isn't
  available, not a replacement for it when it is.
- **Docstrings / comments describing behavior:** treat any specific,
  checkable claim (a status code, an error condition, a default value)
  as a hypothesis, not a fact, until it's traced against the function
  it describes. This project's one confirmed docstring error (the
  duplicate-tag claim) was a specific, checkable claim that wasn't
  checked before the first draft was written — checking closed it in
  under a minute.
- **AI-generated code review comments:** run each comment through a
  reconcile pass before acting on it (Confirmed / Overstated / Wrong /
  Noise — same structure used in `docs/security-review.md` and
  `docs/module4-verification.md`). Two of five comments on this
  project's one reviewed diff were wrong; treating all five as equally
  trustworthy would have introduced a real bug fixing a nonexistent
  one.
- **Security findings:** every AI-reported finding gets a manual
  verdict against the actual file before it goes in a backlog — see
  `docs/security-review.md` section 2, where one AI finding (unpinned
  dependencies) was flatly wrong once the actual `requirements.txt`
  was read.
- **Config/infra files (CI workflows, Dockerfiles):** check against a
  known red-flag list before the first real run, since a bad CI config
  can silently mask failures (`continue-on-error`, `|| true`) rather
  than just being wrong in an obvious way.

## Concrete rules going forward

1. Credentials are never pasted into an AI chat, in any form, for any
   reason — including "just to show the error". If it happens anyway,
   revoke/rotate immediately, before continuing the conversation.
2. Any AI-authored claim about behavior (a docstring, a comment, a
   review finding) that is specific enough to check gets checked
   against the real code or a real test run before it's trusted, not
   after something breaks because of it.
3. AI-generated code review findings and security findings are always
   run through an explicit reconcile pass (Confirmed / Overstated /
   Wrong / Noise) — never applied straight off the AI's list.
4. Code changes proposed outside the current module's stated scope
   (see `AGENTS.md` "Do-not rules") are rejected by default, not
   evaluated case-by-case — scope creep is treated as a red flag on
   its own, independent of whether the specific change looks correct.
5. Every AI-touched file that ships gets attributed in
   `docs/ai-usage.md` (or the module's equivalent log) so the
   verification trail is traceable later, not just at review time.
