# agentic harness

**An enforced, stateful agentic delivery workflow for [Claude Code](https://claude.com/claude-code).**

Most AI-workflow plugins are _suggestions_ — a skill describes the right process and
hopes the model follows it. `agentic harness` adds the missing piece: **hooks that actually
block commits and PRs until each gate passes.** You satisfy the gate, or you bypass it
on purpose. No silent skipping.

It's a lightweight reimagining of the three-layer
[SAFe Agentic Workflow](https://github.com/bybren-llc/safe-agentic-workflow) idea
(Hooks → Commands → Skills), built to **delegate** the work of each gate to the
[superpowers](https://github.com/obra/superpowers) skill set rather than reinventing it.

---

## What it does

A change moves through a phase machine:

```
idle ──/start-work──▶ planned ──▶ implementing ──/pre-pr──▶ ready-for-review ──/end-work──▶ done
```

State is tracked per-project in `.claude/.harness-state.json`. Three layers enforce it:

| Layer        | Mechanism                                             | Role                                                                                                                            |
| ------------ | ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| **Hooks**    | `PreToolUse(Bash)`                                    | The teeth. Blocks `git commit` until verified, `gh pr create` until ready-for-review, and `git push` to `main`/`master` always. |
| **Commands** | `/start-work` `/pre-pr` `/end-work` `/check-workflow` | Run the gate, then advance state.                                                                                               |
| **Skill**    | `harness-orchestrate`                                 | The contract: phase machine + which skill implements each gate + project-overlay loading.                                       |

### Gate → skill map

| Gate           | Requires                                  | Delegates to                                                  | Command                |
| -------------- | ----------------------------------------- | ------------------------------------------------------------- | ---------------------- |
| Stop-the-Line  | Acceptance Criteria + Definition of Done  | `superpowers:brainstorming` → `writing-plans`                 | `/start-work <ticket>` |
| Implementation | code written test-first                   | `superpowers:test-driven-development`, `executing-plans`      | _(during work)_        |
| Verify         | build/tests/linters pass with evidence    | `superpowers:verification-before-completion`                  | `/pre-pr`              |
| Review         | review clean, feedback addressed          | `superpowers:requesting-code-review`, `receiving-code-review` | `/pre-pr`              |
| Integrate      | branch finished, PR opened (human merges) | `superpowers:finishing-a-development-branch`                  | `/end-work`            |

---

## Install

```bash
claude plugin marketplace add anikrauth/agentic-harness     # or a local path to this repo
claude plugin install agentic-harness@agentic-harness
```

> **Heads up — global blast radius.** Once installed, the commit gate applies in
> **every** repo: commits are blocked until the verify gate passes. That's the point
> (real enforcement, not a suggestion), but know it going in. Two escape valves:
>
> - `HARNESS_BYPASS=1` in the environment lets any single gated action through.
> - `claude plugin uninstall agentic-harness@agentic-harness` removes it entirely.

### Requirements

- Claude Code with plugin support.
- `python3` on `PATH` (used by the hook + state CLI; ships with macOS and most Linux).
- The [superpowers](https://github.com/obra/superpowers) plugin, for the skills each gate delegates to. `agentic harness` still runs without it — the gates just won't have a skill to call.

---

## Usage

```bash
/start-work DH-123     # Stop-the-Line: confirm AC/DoD, brainstorm, plan
# ...implement test-first...
/pre-pr                # Verify + review; unblocks commit & PR on pass
/end-work              # Finish the branch / open the PR
/check-workflow        # Print phase, gates passed, what's blocked
```

If a gate blocks you and you genuinely need through:

```bash
HARNESS_BYPASS=1 git commit -m "wip"
```

---

## Project overlays

Drop a `.claude/harness-overlay.md` in any repo. At the verify/review gate, the
`harness-orchestrate` skill loads it and treats every item as a mandatory check —
so a team can layer its own conventions (API rules, RBAC, naming) onto the generic
harness without forking the plugin. No overlay file → the core flow runs unchanged.

See [`examples/harness-overlay.example.md`](examples/harness-overlay.example.md).

---

## How enforcement works

The `PreToolUse(Bash)` hook runs [`hooks/scripts/harness.py gate`](hooks/scripts/harness.py),
which reads the pending command and the project state file, then returns a
`permissionDecision: "deny"` with a reason when a gate isn't met. Commands advance
state via the same script's CLI (`init` / `set-phase` / `set-gate`). State is plain
JSON you can inspect with `/check-workflow`.

---

## License

MIT — see [LICENSE](LICENSE).
