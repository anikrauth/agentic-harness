---
description: QAS gate — run verification and code review; on pass, unblock commits and PR creation.
---

Run the **QAS (quality) gate** before committing or opening a PR.

Do this in order:

1. **Load project overlay (if present).** If `./.claude/harness-overlay.md` exists,
   read it and treat every item as a mandatory check for this gate. (In dealer-hq
   this is the CLAUDE.md conventions checklist.)
2. **Verify.** Invoke `superpowers:verification-before-completion` — run the actual
   build/tests/linters and confirm the change does what it should. Evidence before
   assertions. If anything fails, stop and fix; do not advance the gate.
3. **Mark verified.** Only after verification passes with evidence:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/harness.py" set-gate "$(pwd)" verified true
   ```

   Commits are now unblocked.
4. **Review.** Invoke `superpowers:requesting-code-review`. If review returns
   feedback, invoke `superpowers:receiving-code-review`, address it, and re-run
   verification (step 2) before continuing.
5. **Mark reviewed + ready.** Once review is clean:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/harness.py" set-gate "$(pwd)" reviewed true
   python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/harness.py" set-phase "$(pwd)" ready-for-review
   ```

   `gh pr create` is now unblocked. Use `/end-work` to open the PR.
