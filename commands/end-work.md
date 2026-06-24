---
description: Integrate gate — finish the development branch (merge, PR, or cleanup) and close out the workflow.
---

Close out harness-governed work.

Precondition: the QAS gate must have passed (phase `ready-for-review`). If not, run
`/pre-pr` first — PR creation is blocked until then.

Do this in order:

1. **Finish the branch.** Invoke `superpowers:finishing-a-development-branch` to
   choose how to integrate (open PR, merge, or clean up). PRs are created here;
   merging to main/master stays with the human (pushes to protected branches are
   blocked by the harness).
2. **Mark done.**

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/harness.py" set-phase "$(pwd)" done
   ```

The workflow is complete. Starting new work resets the cycle via `/start-work`.
