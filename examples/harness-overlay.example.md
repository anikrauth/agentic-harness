# Example project overlay

Copy this to `.claude/harness-overlay.md` in your own repo and replace the items with
your team's conventions. At the verify/review gate (`/pre-pr`), the `harness-orchestrate`
skill loads this file and treats every item as a mandatory check before the gate passes.

Delete what doesn't apply; the list below is illustrative.

## API / backend
- [ ] Every route handler is authenticated.
- [ ] Inputs validated before reaching business logic.
- [ ] Errors return typed/structured responses — no leaking stack traces.

## Data
- [ ] Queries scoped to the current tenant/user.
- [ ] Destructive operations guarded against unbounded matches.

## Frontend
- [ ] No raw `fetch()` — use the shared API client.
- [ ] Components follow the project's naming and import conventions.

## Hygiene
- [ ] No secrets or `process.env` access outside the config module.
- [ ] Commit message follows the project's convention (e.g. Conventional Commits).
