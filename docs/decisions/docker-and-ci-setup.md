# Technical Decision Note: CI and Docker Setup

## Context

The Task Tracker had working code and tests (Modules 1-3, plus the
mid-course due-dates/tags features) but no automated way to catch a
broken change before it landed, and no way to run the app outside a
developer's own machine with its own manually-installed dependencies.
Module 4 asked for both: a CI pipeline that actually fails on a broken
test, and a container that runs the app safely and consistently.

## Decision

Added a single GitHub Actions workflow (`.github/workflows/ci.yml`) that
runs `pytest -v` on every push and on pull requests into `main`, using a
pinned Python 3.11 on `ubuntu-latest` — no deployment step, just the test
suite. Added a multi-stage `Dockerfile`: a builder stage installs
dependencies into `/install`, and a slim `python:3.11-slim` runtime stage
copies in only that installed dependency tree plus `app/`, runs as a
non-root `app` user, and exposes a `HEALTHCHECK` against `/health`. A
`.dockerignore` keeps `.env`, `.git`, virtual environments, caches, and
files not needed at runtime (tests, frontend, docs) out of the build
context.

## Alternatives Considered

- **Single-stage Dockerfile** (`FROM python:3.11-slim`, `COPY . .`,
  `pip install`, run as root). Simpler to write, but bakes the whole repo
  (including `.git`, tests, docs, and anything not excluded) into the
  image and runs the app as root inside the container — rejected on
  both size and security grounds.
- **`python:3.11` (non-slim) base image.** Rejected — much larger image
  with build tooling that isn't needed at runtime, when `-slim` is
  sufficient for a pure-Python dependency set like this project's.
- **CI running on multiple Python versions (a matrix build).** Rejected
  as unnecessary scope for a course project targeting one specific
  runtime version (3.11, matching `CLAUDE.md` and local dev); a matrix
  would also slow down every push for a benefit nobody asked for here.
- **CI that also builds and pushes the Docker image, or deploys
  somewhere.** Rejected — the module explicitly scoped this to CI-for-
  tests only; deployment automation adds risk and scope the lecture
  didn't ask for, and the project has no hosting target to deploy to.
- **Running the container as root** (skip the `useradd`/`USER app`
  steps). Rejected outright — root-in-container is a well-known
  container security anti-pattern; a compromised process running as root
  has far more blast radius than one running as an unprivileged user.

## Trade-offs

Choosing a multi-stage build over a single-stage one costs a slightly
more complex Dockerfile (two `FROM` blocks instead of one) in exchange
for a smaller, more auditable runtime image. Pinning CI to exactly Python
3.11 costs the ability to catch a version-specific regression on, say,
3.12 or 3.13 — acceptable here because CLAUDE.md and local development
both already target 3.11 as the project's one supported version. Keeping
CI scoped to "run the tests" (no build/deploy) means CI can't catch a
broken Docker build on its own; that's still a manual, local check
(`docker build` + the local verification commands) rather than an
automated one.

## Consequences

- A broken test now fails the GitHub Actions run instead of silently
  merging — verified with a deliberate green → red → green cycle (see
  `docs/module4-verification.md`).
- The app can be built and run in a container identical to CI's Python
  version, without any of a developer's local machine differences.
- The Docker image never contains `.env`, `.git`, or test/doc files —
  smaller image, smaller secret-leak surface.
- Anyone extending this project (a real database, auth, a new dependency
  that needs compiling) will need to revisit the Dockerfile's builder
  stage, since it currently assumes pure-Python/prebuilt-wheel
  dependencies with no system build tooling installed.

## Open Questions

- The backend's `GET /tasks?tag=` filter does an exact case-insensitive
  match, but the frontend board's own tag filter box does a substring
  match — found during the Module 4 AI-review pass (see
  `docs/module4-verification.md`, review comment #1). Not resolved here
  since it predates this module's scope; worth deciding whether the API
  should also support substring matching, or the frontend should switch
  to exact match, before either behavior is relied on elsewhere.
- CI currently only runs the backend's pytest suite. There's no
  automated check of the frontend at all (no JS tests, no browser
  automation) — acceptable for a vanilla-JS single file today, but would
  need addressing if the frontend grows.
- I would do this differently next time by adding the CI workflow
  *before* the due-dates/tags feature work in the mid-course project,
  not after — having it in place earlier would have caught the
  duplicate-route bug and the CSS-specificity bug from Modules 2-3
  automatically instead of relying on manually running pytest and
  manually checking the browser.
