---
description: Print the current harness phase, which gates have passed, and what is blocked.
---

Report the current harness workflow state for this project.

Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/harness.py" get "$(pwd)"
```

Then summarize for the user, in plain terms:

- Current **phase** and **ticket**.
- Which **gates** have passed (`stop_the_line`, `verified`, `reviewed`) and which remain.
- What is currently **blocked**: commits are blocked until `verified`; `gh pr create`
  is blocked until phase `ready-for-review`; pushes to main/master are always blocked.
- The **next command** to run (`/start-work`, continue implementing, `/pre-pr`, or `/end-work`).
