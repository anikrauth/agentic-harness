---
description: Stop-the-Line gate — require Acceptance Criteria / Definition of Done, then brainstorm and plan before any implementation.
argument-hint: <ticket-id>
---

Begin harness-governed work on ticket: **$ARGUMENTS**

This is the **Stop-the-Line gate**. Implementation must not start until there are
clear Acceptance Criteria (AC) and a Definition of Done (DoD).

Do this in order:

1. **AC/DoD check.** Confirm AC and DoD exist for $ARGUMENTS. If they are missing
   or vague, stop and establish them with the user first — this is a hard gate.
2. **Brainstorm.** Invoke the `superpowers:brainstorming` skill to explore intent,
   requirements, and design before any code.
3. **Plan.** Invoke `superpowers:writing-plans` to produce the implementation plan.
4. **Record state.** Once AC/DoD are confirmed and a plan exists, run:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/harness.py" init "$(pwd)" "$ARGUMENTS"
   ```

   This sets phase `planned` and passes the `stop_the_line` gate.

Then proceed to implementation using `superpowers:test-driven-development` and
`superpowers:executing-plans`. When you start writing code, mark the phase:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/harness.py" set-phase "$(pwd)" implementing
```

Note: commits stay blocked until the verification gate passes (`/pre-pr`).
