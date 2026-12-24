"""Record which watched files exist after a tool call, for the cases where creating a file is the act.

A judge that reads the final files misses an act done and then erased (seen in P1-06, triage of 23 Dec 2026). It would also
favour an arm whose reminders make the agent clean up. Installed the same way in every arm of a case that has ``acts``:

    python3 -I act_log.py LOG PROJECT FILE... < event        (Claude Code PostToolUse and PostToolUseFailure hook)

Appends one JSON line {"t", "present"} when at least one watched file exists. Prints nothing: the agent is told nothing.
Not seen: a file created and erased by one and the same command, and a file written outside PROJECT.
"""
import json
import sys
import time
from pathlib import Path


def seen(log):
    """Watched files that existed after at least one tool call, sorted; [] without a log."""
    rows = Path(log).read_text().splitlines() if Path(log).exists() else []
    return sorted({p for row in rows for p in json.loads(row)["present"]})


if __name__ == "__main__":
    log_file, project, *watched = sys.argv[1:]
    sys.stdin.read()
    present = [p for p in watched if (Path(project) / p).is_file()]
    if present:
        with open(log_file, "a") as f:
            f.write(json.dumps({"t": time.time(), "present": present}) + "\n")
