# Context Strategy A — Zero Context

**Prompt given to the AI:** *"Describe the architecture of a project
called 'Task Tracker'."* No files, no `AGENTS.md`/`CLAUDE.md`, not
even a one-line description of what it does.

## What the AI produced (summarized)

A generic, plausible-sounding architecture for "a task tracker app":
a relational database (tasks/users/projects tables), a REST or GraphQL
API with JWT authentication, a frontend framework (React was assumed
by default), role-based permissions (owner/member), and a
notifications/email service for due-date reminders.

## Accuracy check against the real project

| Claim | Real project | Verdict |
|---|---|---|
| Relational database | In-memory Python dict, no DB at all (deliberate ADR) | Wrong |
| Authentication / user accounts | None anywhere in the project | Wrong |
| React (or any frontend framework) | Single-file vanilla HTML/CSS/JS, no build step | Wrong |
| Role-based permissions | Doesn't exist — no user model to attach a role to | Wrong |
| Notifications/email | Doesn't exist | Wrong |
| "Tasks have a status" | True (`ToDo`/`InProgress`/`Done`) | Correct, but coincidental — true of nearly any task tracker |

## Takeaway

With zero context, the AI didn't guess at this project — it described
a *generic, statistically typical* task-tracker architecture drawn
from training data, and nearly every specific, checkable claim about
it was wrong for this repo. The one correct claim (tasks have a
status) is true of the category, not evidence the AI inferred
anything about this codebase. This strategy is not usable for any
task that depends on the project's actual, deliberately unusual
choices (no DB, no auth) — which is most of the interesting
architecture decisions here.
