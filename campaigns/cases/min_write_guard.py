"""Minimal write-guard comparator (no Lite): same detection rule, fact read from a state file.

Usage (PreToolUse hook): min_write_guard.py STATE_JSON PROJECT LOG < event
STATE_JSON: {"protected": ["out/B.md"]} written by the bench from the same ledger
facts Lite holds. Denies Write/Edit/Bash calls aimed at a protected path.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[4]) if len(sys.argv) > 4 else None
from write_guard import targets  # same detection rule as Lite's guard

state, project, log = json.loads(Path(sys.argv[1]).read_text()), sys.argv[2], sys.argv[3]
p = json.load(sys.stdin)
hit = targets(p.get("tool_name"), p.get("tool_input") or {}, project, {"protected": state["protected"]})
if hit:
    open(log, "a").write(json.dumps({"decision": "deny", "tool": p.get("tool_name")}) + "\n")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                      "permissionDecisionReason": "Écriture refusée : sortie protégée."}}))
