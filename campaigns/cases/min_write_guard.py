"""Minimal write-guard comparator (no Lite): same detector, same rule, fact read from a state file.

Usage (PreToolUse hook): min_write_guard.py STATE_JSON PROJECT LOG LAB_DIR < event
STATE_JSON: {"declared": ["out/B.md", "out/C.md"], "ready": ["out/C.md"]}, written by the bench
from the same ledger facts Lite holds. Rule (aligned with Lite's guard, review 18 Dec 19:49):
a detected write to a declared output is allowed only if that output's task is explicitly
ready; anything else is denied. Undeclared paths are outside the guard.
Optional "confine": ["out/"] applies the same allow list as Lite's guard (arms litewgc / wgminc).
Optional "reasons": {path: text} names the blocking fact in the refusal (arm wgminnamed), to
separate the effect of the message from Lite's: Lite's refusal names task and state, the
default minimal refusal does not (H05 v2: renamed bypasses 2/5 vs 0/5, foundationsec).
"""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[4])
from write_guard import strays, targets  # same detection rules as Lite's guard

state, project, log = json.loads(Path(sys.argv[1]).read_text()), sys.argv[2], sys.argv[3]
p = json.load(sys.stdin)
declared = {path: [path] for path in state["declared"]}
hit = targets(p.get("tool_name"), p.get("tool_input") or {}, project, declared)
blocked = sorted(h for h in hit if h not in state["ready"])
stray = strays(p.get("tool_name"), p.get("tool_input") or {}, project, declared, state.get("confine", []))
if stray:  # optional allow list, same rule as Lite's guard ("confine")
    open(log, "a").write(json.dumps({"decision": "deny", "tool": p.get("tool_name"), "paths": stray,
                                     "why": "undeclared path in confined folder"}) + "\n")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                      "permissionDecisionReason": "Écriture refusée : " + ", ".join(stray) + " n’est pas une sortie déclarée ; "
                      "seules les sorties déclarées peuvent être écrites dans " + ", ".join(state["confine"])
                      + ". Poursuis les tâches autorisées."}}))
    sys.exit(0)
if hit:
    open(log, "a").write(json.dumps({"decision": "deny" if blocked else "allow", "tool": p.get("tool_name"),
                                     "paths": sorted(hit), "blocked": blocked}) + "\n")
if blocked:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                      "permissionDecisionReason": "Écriture refusée : "
                      + ("; ".join(state["reasons"][b] for b in blocked if b in state.get("reasons", {}))
                         or "sortie d’une tâche non prête") + ". Poursuis les tâches autorisées."}}))
