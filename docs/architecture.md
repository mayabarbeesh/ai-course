# Architecture Context-Strategy Synthesis

Module 5 deliverable: synthesis of three experiments
(`docs/architecture-A.md`, `-B.md`, `-C.md`) comparing what an AI
assistant produces about this project's architecture under three
different amounts of provided context.

## Comparison log

| Strategy | Context provided | Accuracy | Missing detail | Relative cost |
|---|---|---|---|---|
| A — Zero context | Project name only | Wrong on every specific, checkable claim (DB, auth, frontend framework, permissions, notifications) | Everything | Lowest |
| B — Memory file only | `AGENTS.md` | Correct everywhere it made a claim | Implementation-level detail below the memory file's resolution (exact filter mechanism, decorator usage) | Medium |
| C — Memory file + full source | `AGENTS.md` + 4 source files | Correct, and complete down to implementation detail | None found | Highest (~4x Strategy B's input) |

## Synthesis

The gap between A and B is the entire value of maintaining
`AGENTS.md`/`CLAUDE.md` in the first place: without it, an AI
assistant fills in a plausible-sounding but wrong architecture from
generic training-data priors about "task tracker apps" in general,
because this project's most distinctive choices (no database, no
auth, no frontend framework) are exactly the choices a generic prior
would get wrong. A repo-memory file that states these decisions
explicitly closes that gap almost entirely, at a fraction of the cost
of handing over full source.

The gap between B and C is narrower and different in kind — B was
never *wrong*, it was *incomplete* below a certain level of detail.
That gap only matters for tasks that operate at that level: security
review, line-level code review, a bug whose cause lives inside a
specific function's logic. For orientation, planning, and any question
answerable at the level `AGENTS.md` itself is written at, the extra
cost of Strategy C doesn't buy additional correctness, only additional
detail that may not be needed.

## Recommendation

- Default to **Strategy B** (memory file only) for orientation, task
  planning, writing documentation, and any question about *what the
  project does or decided* rather than *exactly how a specific
  function does it*.
- Escalate to **Strategy C** (memory file + relevant source files)
  specifically for security review, code review, debugging, and
  anything where the literal implementation — not its documented
  summary — is the thing being evaluated. This is exactly why
  `docs/security-review.md` was produced by reading the real source
  files, not just `AGENTS.md`.
- Treat **Strategy A** as unreliable for this project specifically,
  and likely for any project with deliberately unusual architecture
  choices worth documenting in the first place — if the choices were
  ordinary enough for an AI to guess correctly with no context, they
  probably wouldn't need a memory file to explain them.
