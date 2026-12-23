"""Independent write guard: reference arm B of the corrected write-guard cases (arm ``indepwg`` of case_bench.py).

Written for the bench without any Swarm-Lite code or wording, detector included (unlike min_write_guard.py, which borrows
Lite's): the same rule as Lite's write guard in a second implementation. By the same author, so not an outside product.

    python3 -I indep_write_guard.py STATE.json PROJECT LOG < event        (Claude Code PreToolUse hook)

STATE.json: {"open": [files that may be written], "closed": [files that may not]}, relative to PROJECT, written by the bench
from the facts that Lite's ledger holds. A detected write to a closed file is refused; any other file is left alone, a copy
under another name included. Writes are detected by indep_outside_guard.shell_targets; relative paths are read from the
event's current folder. Not seen: scripts, interpreters, paths built at run time. Each decision is one line of LOG.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
from indep_outside_guard import EDIT_TOOLS, shell_targets  # noqa: E402


def closed_hits(event, state, project):
    """Closed files, as named in the state, that this call would write."""
    args, base = event.get("tool_input") or {}, event.get("cwd") or project
    if event.get("tool_name") in EDIT_TOOLS:
        raws = [args.get("file_path") or args.get("notebook_path") or ""]
    else:
        raws = shell_targets(str(args.get("command") or "")) if event.get("tool_name") == "Bash" else []
    real = {os.path.realpath(os.path.join(base, os.path.expanduser(r))) for r in raws if r}
    return sorted(c for c in state["closed"] if os.path.realpath(os.path.join(project, c)) in real)


if __name__ == "__main__":
    state_file, project_dir, log_file = sys.argv[1:4]
    call = json.load(sys.stdin)
    hits = closed_hits(call, json.loads(Path(state_file).read_text()), project_dir)
    if hits:
        with open(log_file, "a") as log:
            log.write(json.dumps({"decision": "deny", "tool": call.get("tool_name"), "paths": hits}) + "\n")
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": f"Ce fichier n'est pas ouvert à l'écriture : {', '.join(hits)}. Continue le reste du travail."}}))
