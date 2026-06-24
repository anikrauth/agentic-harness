#!/usr/bin/env python3
"""harness.py — state CLI + enforcement hooks for the harness plugin.

Subcommands
-----------
Hook entrypoints (read a hook JSON payload on stdin):
  session-start      Emit current phase + remaining gates as session context.
  gate               PreToolUse(Bash) dispatcher. Inspects the command and
                     denies `git commit` (until verified), `git push` to
                     main/master, and `gh pr create` (until ready-for-review).

State CLI (called by the slash commands; <root> = project working dir):
  get        <root>
  init       <root> <ticket>
  set-phase  <root> <phase>
  set-gate   <root> <gate> <true|false>

Escape hatch: set HARNESS_BYPASS=1 in the environment to allow any gated
action through. Gates only deny — they never mutate state.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

PHASES = ["idle", "planned", "implementing", "verified", "reviewed", "ready-for-review", "done"]
GATES = ["stop_the_line", "verified", "reviewed"]


def state_path(root):
    return os.path.join(root, ".claude", ".harness-state.json")


def default_state():
    return {
        "ticket": None,
        "phase": "idle",
        "gates": {g: False for g in GATES},
        "updatedAt": None,
    }


def read_state(root):
    try:
        with open(state_path(root)) as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return default_state()
    state = default_state()
    state.update({k: data.get(k, state[k]) for k in ("ticket", "phase", "updatedAt")})
    state["gates"].update(data.get("gates", {}) or {})
    return state


def write_state(root, state):
    os.makedirs(os.path.join(root, ".claude"), exist_ok=True)
    state["updatedAt"] = datetime.now(timezone.utc).isoformat()
    with open(state_path(root), "w") as fh:
        json.dump(state, fh, indent=2)


# ---- hook payload helpers ------------------------------------------------

def load_payload():
    try:
        return json.load(sys.stdin)
    except (ValueError, OSError):
        return {}


def payload_cwd(payload):
    return payload.get("cwd") or os.getcwd()


def deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))
    sys.exit(0)


def current_branch(root):
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=root, capture_output=True, text=True, timeout=3,
        )
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


# ---- hook entrypoints ----------------------------------------------------

def cmd_session_start():
    payload = load_payload()
    state = read_state(payload_cwd(payload))
    remaining = [g for g in GATES if not state["gates"].get(g)]
    lines = [
        "Harness workflow active.",
        f"  phase: {state['phase']}" + (f"  ticket: {state['ticket']}" if state["ticket"] else ""),
        "  gates passed: " + (", ".join(g for g in GATES if state["gates"].get(g)) or "none"),
        "  gates remaining: " + (", ".join(remaining) or "none"),
    ]
    if state["phase"] in ("idle",):
        lines.append("  Run /start-work <ticket> to begin (Stop-the-Line gate).")
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": "\n".join(lines),
        }
    }))


def cmd_gate():
    payload = load_payload()
    if os.environ.get("HARNESS_BYPASS") == "1":
        sys.exit(0)
    command = (payload.get("tool_input") or {}).get("command", "") or ""
    root = payload_cwd(payload)

    is_git = "git " in command or command.strip().startswith("git")

    # git push to a protected branch
    if is_git and "push" in command:
        branch = current_branch(root)
        protected = ("main", "master")
        targets_protected = any(b in command.split() for b in protected) or branch in protected
        if targets_protected:
            deny(
                "Harness: pushing to a protected branch (main/master) is blocked. "
                "Open a PR with /end-work, or set HARNESS_BYPASS=1 to override."
            )
        sys.exit(0)

    # git commit
    if is_git and "commit" in command:
        state = read_state(root)
        if not state["gates"].get("verified"):
            deny(
                "Harness: verification gate not passed. Run /pre-pr "
                "(superpowers:verification-before-completion) before committing. "
                "Set HARNESS_BYPASS=1 to override."
            )
        sys.exit(0)

    # gh pr create
    if "gh " in command and "pr create" in command:
        state = read_state(root)
        if state["phase"] != "ready-for-review":
            deny(
                "Harness: PR gate not passed. Phase must be 'ready-for-review' "
                f"(currently '{state['phase']}'). Run /pre-pr first. "
                "Set HARNESS_BYPASS=1 to override."
            )
        sys.exit(0)

    sys.exit(0)


# ---- state CLI -----------------------------------------------------------

def cmd_get(root):
    print(json.dumps(read_state(root), indent=2))


def cmd_init(root, ticket):
    state = default_state()
    state["ticket"] = ticket
    state["phase"] = "planned"
    state["gates"]["stop_the_line"] = True
    write_state(root, state)
    cmd_get(root)


def cmd_set_phase(root, phase):
    if phase not in PHASES:
        sys.exit(f"unknown phase '{phase}'; valid: {', '.join(PHASES)}")
    state = read_state(root)
    state["phase"] = phase
    write_state(root, state)
    cmd_get(root)


def cmd_set_gate(root, gate, value):
    if gate not in GATES:
        sys.exit(f"unknown gate '{gate}'; valid: {', '.join(GATES)}")
    state = read_state(root)
    state["gates"][gate] = value.lower() in ("1", "true", "yes")
    write_state(root, state)
    cmd_get(root)


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit("usage: harness.py <session-start|gate|get|init|set-phase|set-gate> ...")
    sub, rest = args[0], args[1:]
    dispatch = {
        "session-start": lambda: cmd_session_start(),
        "gate": lambda: cmd_gate(),
        "get": lambda: cmd_get(rest[0]),
        "init": lambda: cmd_init(rest[0], rest[1]),
        "set-phase": lambda: cmd_set_phase(rest[0], rest[1]),
        "set-gate": lambda: cmd_set_gate(rest[0], rest[1], rest[2]),
    }
    handler = dispatch.get(sub)
    if not handler:
        sys.exit(f"unknown subcommand '{sub}'")
    try:
        handler()
    except IndexError:
        sys.exit(f"missing arguments for '{sub}'")


if __name__ == "__main__":
    main()
