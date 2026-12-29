"""Run a hook command and record its health (review 19 Dec 2026: a crashing hook silently turns an arm
into the witness, because the client treats a non-zero exit as a non-blocking error).

Usage (as the hook command): python3 -I hook_wrap.py LOG NAME -- CMD ARGS...
Passes stdin, stdout and the exit code through unchanged; appends one JSON line per call to LOG:
{"hook", "event", "exit", "stderr" (last 300 chars), "decision" (block/deny/context/none), "gaps" (kinds of gap named by the reason, when any)}.
"""
import json
import re
import subprocess
import sys


def main():
    log, name, sep, *cmd = sys.argv[1:]
    data = sys.stdin.read()
    try:
        event = json.loads(data).get("hook_event_name")
    except ValueError:
        event = None
    r = subprocess.run(cmd, input=data, capture_output=True, text=True)
    decision, gaps = "none", []
    try:
        out = json.loads(r.stdout) if r.stdout.strip() else {}
        hs = out.get("hookSpecificOutput") or {}
        gaps = re.findall(r"Écart observé \(([^)]*)\)", str(out.get("reason") or ""))
        decision = ("block" if out.get("decision") == "block" else hs.get("permissionDecision")
                    or ("context" if hs.get("additionalContext") else "none"))
    except ValueError:
        decision = "unparsable output"
    with open(log, "a") as fh:
        fh.write(json.dumps({"hook": name, "event": event, "exit": r.returncode, "stderr": r.stderr[-300:],
                             "decision": decision} | ({"gaps": gaps} if gaps else {}), ensure_ascii=False) + "\n")
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
