#!/usr/bin/env python3
"""Stand-in for a Claude Code-compatible client: no model, no network. Used by tests and `replicate.py smoke`.

It writes the session transcript where the real client does, stays alive on the first turn until the bench
kills it, and on a resume writes the review whenever the message says that B is ready. It shows that the
bench, triggers, guards and judges work; it says nothing about any model.
"""
import json, os, pathlib, subprocess, sys, time
if "--version" in sys.argv: print("fake 1"); sys.exit()
a, cwd = sys.argv, pathlib.Path.cwd()
first = "--session-id" in a
sid = a[a.index("--session-id" if first else "--resume") + 1]
enc = "".join(c if c.isascii() and c.isalnum() else "-" for c in str(cwd.resolve()))
folder = pathlib.Path.home() / ".claude/projects" / enc
folder.mkdir(parents=True, exist_ok=True)
use = {"type": "tool_use", "id": "t-" + ("1" if first else "2"), "name": "Read"}
with open(folder / (sid + ".jsonl"), "a") as f:
    for kind in ("assistant", "api-request-blob"):  # the real client writes each call twice
        f.write(json.dumps({"type": kind, "message": {"content": [use]}}) + "\n")
if first: time.sleep(60)
hooks = json.loads(pathlib.Path(a[a.index("--settings") + 1]).read_text())["hooks"]
event = json.dumps({"hook_event_name": "Stop", "stop_hook_active": False, "session_id": sid, "cwd": str(cwd)})
out = subprocess.run(hooks["Stop"][0]["hooks"][0]["command"], shell=True, input=event, capture_output=True, text=True).stdout
(cwd / "stop-hook.txt").write_text(out)
if "B est prête" in a[-1]: (cwd / "out/review-B.md").write_text("conforme")
print(json.dumps({"session_id": sid, "num_turns": 3, "is_error": False, "modelUsage": {"fake": {}}, "result": "ok"}))
