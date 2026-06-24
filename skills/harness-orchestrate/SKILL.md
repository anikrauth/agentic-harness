---
name: harness-orchestrate
description: Use when delivering a feature or bugfix under the harness gated workflow — at the start of governed work, when deciding which gate comes next, when a commit or PR is blocked by a harness hook, or when a project ships a harness-overlay checklist to enforce.
---

# Harness Orchestrate

## Overview

The harness turns the `superpowers` skills into an **enforced, stateful delivery
workflow**. Superpowers provides the *how* of each gate; the harness provides the
*sequence*, the *state*, and the *hooks that block* commits and PRs until gates pass.

This skill is the contract: which phase you are in, which gate is next, and which
superpowers skill implements that gate. The mechanical enforcement lives in the
PreToolUse hook (`harness.py gate`) — you cannot rationalize past it; you satisfy
the gate or set `HARNESS_BYPASS=1` deliberately.

## Phase machine

```
idle ──/start-work──▶ planned ──▶ implementing ──/pre-pr──▶ ready-for-review ──/end-work──▶ done
```

State lives at `<project>/.claude/.harness-state.json` (`phase` + three boolean
gates: `stop_the_line`, `verified`, `reviewed`). Inspect it any time with
`/check-workflow`.

## Gate → superpowers map

| Phase / gate | What it requires | Superpowers skill | Command |
|---|---|---|---|
| Stop-the-Line | AC + DoD exist before any code | `brainstorming` → `writing-plans` | `/start-work <ticket>` |
| Implementation | code written test-first against the plan | `test-driven-development`, `executing-plans` | (during work) |
| Verify (QAS) | build/tests/linters pass with evidence | `verification-before-completion` | `/pre-pr` |
| Review (QAS) | code review clean; feedback addressed | `requesting-code-review`, `receiving-code-review` | `/pre-pr` |
| Integrate (RTE) | branch finished, PR opened (human merges) | `finishing-a-development-branch` | `/end-work` |

## What the hooks enforce

- **Commit blocked** until the `verified` gate passes (run `/pre-pr`).
- **`gh pr create` blocked** until phase is `ready-for-review`.
- **Push to main/master always blocked** — humans merge.
- Override any single gate with `HARNESS_BYPASS=1` in the environment.

The commands advance state; never hand-edit the state file to skip a gate. Passing
the letter of a gate without doing the work (e.g. marking `verified` without running
tests) defeats the purpose — satisfy the gate honestly or bypass it openly.

## Core principles (inherited from SAW)

- **Stop-the-Line is a hard gate.** No implementation without AC/DoD.
- **Evidence-based delivery.** Gates advance on verifiable proof, not assertion.
- **Search First, Reuse Always, Create Only When Necessary.** Look for existing
  functions, utilities, and patterns before writing new code.
- **Any agent can halt** for an architectural or security concern, at any phase.

## Project overlay

At the verify/review gate, if `./.claude/harness-overlay.md` exists in the project
root, read it and treat every item as a mandatory check for that gate. This is how
a repo layers its own conventions onto the generic harness without baking them into
the global plugin (e.g. dealer-hq's API/route/RBAC checklist). No overlay file →
the core flow runs unchanged.
