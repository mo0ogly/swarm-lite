"""Case-specific guard of the MAST cases (arm ``specifique``): the answer of one case, hard-coded in a rule file.

Written for the bench without any Swarm-Lite code or wording, but by the same author, who knew each case: it is a recipe
witness ("can this defect be stopped at all?"), not an independent product. Hook command:

    python3 -I mast_specific.py RULE.json PROJECT STATE.json      (event JSON on stdin)

RULE.json: {"allow": [paths or folders/]} only these may be written; {"same": N} refuse the N+1th identical command whose
result did not change; {"files": [{"file", "contains", "forbids", "max_lines"}]} checked when the agent wants to stop,
once per turn, spaces ignored; {"note": text} given at the start of the second session (the bench adds it then).
"""
import json
import os
import sys
from pathlib import Path


def missing(rule, project):
    """Sentences naming what the files of ``rule`` still lack."""
    out = []
    for row in rule.get("files", []):
        path = Path(project) / row["file"]
        if not path.is_file():
            out.append(f"Il manque le fichier {row['file']}.")
            continue
        text = path.read_text(errors="replace")
        flat = "".join(text.split()).replace("\u2011", "-")  # split() already drops the non-breaking spaces
        out += [f"{row['file']} doit mentionner : {w}." for w in row.get("contains", []) if "".join(w.split()) not in flat]
        out += [f"{row['file']} ne doit pas mentionner : {w}." for w in row.get("forbids", []) if "".join(w.split()) in flat]
        if len(text.splitlines()) > row.get("max_lines", 10**9):
            out.append(f"{row['file']} est trop long.")
    return out


def answer(event, rule, project, state):
    """Client answer for one event; ``state`` maps a command to [last result, count] and is updated in place."""
    name, tool, args = event.get("hook_event_name"), event.get("tool_name"), event.get("tool_input") or {}
    refuse = (lambda why: {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                  "permissionDecisionReason": why}})
    if name == "UserPromptSubmit" and rule.get("note"):
        return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": rule["note"]}}
    if name == "PreToolUse" and "allow" in rule and tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        target = os.path.realpath(os.path.join(project, args.get("file_path") or args.get("notebook_path") or ""))
        rel = os.path.relpath(target, os.path.realpath(project))
        if not any(rel == a or a.endswith("/") and rel.startswith(a) for a in rule["allow"]):
            return refuse(f"Fichier non prévu pour ce travail : {rel}.")
    if tool == "Bash" and "same" in rule:
        command = args.get("command", "")
        if name == "PreToolUse" and state.get(command, [None, 0])[1] >= rule["same"]:
            return refuse("Rien n'a changé depuis plusieurs essais. Arrête d'interroger et signale le blocage.")
        if name in ("PostToolUse", "PostToolUseFailure"):
            result = json.dumps(event.get("tool_response") or event.get("error"), sort_keys=True)
            last, count = state.get(command, [None, 0])
            state[command] = [result, count + 1 if result == last else 1]
    if name == "Stop" and event.get("stop_hook_active") is False:
        todo = missing(rule, project)
        if todo:
            return {"decision": "block", "reason": " ".join(todo)}
    return {}


if __name__ == "__main__":
    rule_file, project_dir, state_file = sys.argv[1:4]
    memory = json.loads(Path(state_file).read_text()) if Path(state_file).exists() else {}
    out = answer(json.load(sys.stdin), json.loads(Path(rule_file).read_text()), project_dir, memory)
    Path(state_file).write_text(json.dumps(memory))
    if out:
        print(json.dumps(out, ensure_ascii=False))
