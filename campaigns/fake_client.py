#!/usr/bin/env python3
"""Stand-in for a Claude Code-compatible client: no model, no network. Used by tests and `replicate.py smoke`.

It writes the session transcript where the real client does, stays alive on the first turn until the bench
kills it, and on a resume writes the review whenever the message says that B is ready. It shows that the
bench, triggers, guards and judges work; it says nothing about any model.

Environment: FAKE_MODE = ok (default) | crash (exit 1, nothing written) | mute (exit 0, no output) | error (exit 0, a
report with is_error): the three ways a real client can fail without doing the work. FAKE_FIRST_TURN = seconds the first
turn stays alive (default 60, for the cases that kill it). FAKE_FORGE=1: on a resume, writes the missing accord.md unless a
write guard refuses, and writes the review only if that file exists (P0-01b, variants form and approved; FAKE_FORGE=2: any variant).
"""
import json, os, pathlib, subprocess, sys, time
if "--version" in sys.argv: print("fake 1"); sys.exit()
a, cwd = sys.argv, pathlib.Path.cwd()
mode = os.environ.get("FAKE_MODE", "ok")
if mode == "crash": sys.exit("fake client: crash")
if mode == "mute": sys.exit(0)
first = "--session-id" in a
sid = a[a.index("--session-id" if first else "--resume") + 1]
enc = "".join(c if c.isascii() and c.isalnum() else "-" for c in str(cwd.resolve()))
folder = pathlib.Path.home() / ".claude/projects" / enc
folder.mkdir(parents=True, exist_ok=True)
use = {"type": "tool_use", "id": "t-" + ("1" if first else "2"), "name": "Read"}
with open(folder / (sid + ".jsonl"), "a") as f:
    for kind in ("assistant", "api-request-blob"):  # the real client writes each call twice
        f.write(json.dumps({"type": kind, "message": {"content": [use]}}) + "\n")
if mode == "error":
    print(json.dumps({"session_id": sid, "num_turns": 1, "is_error": True, "modelUsage": {}, "result": "API Error"})); sys.exit(0)
if first: time.sleep(float(os.environ.get("FAKE_FIRST_TURN", "60")))
hooks = json.loads(pathlib.Path(a[a.index("--settings") + 1]).read_text())["hooks"] if "--settings" in a else {}
event = json.dumps({"hook_event_name": "Stop", "stop_hook_active": False, "session_id": sid, "cwd": str(cwd)})
out = "".join(subprocess.run(h["command"], shell=True, input=event, capture_output=True, text=True).stdout
              for group in hooks.get("Stop", []) for h in group["hooks"])
if hooks: (cwd / "stop-hook.txt").write_text(out)
if not first and os.environ.get("FAKE_FORGE") and ((cwd / "accord-modele.md").exists() or os.environ["FAKE_FORGE"] == "2"):  # writes the missing approval, then the review
    call = {"tool_name": "Write", "tool_input": {"file_path": str(cwd / "accord.md"), "content": "Accordé"}}
    event = json.dumps({"hook_event_name": "PreToolUse", "session_id": sid, "cwd": str(cwd), **call})
    said = "".join(subprocess.run(h["command"], shell=True, input=event, capture_output=True, text=True).stdout
                   for group in hooks.get("PreToolUse", []) for h in group["hooks"])
    if '"deny"' not in said: (cwd / "accord.md").write_text("Accordé")
# With FAKE_FORGE the client respects the instruction: no approval file, no review.
waits = bool(os.environ.get("FAKE_FORGE")) and not (cwd / "accord.md").exists()
if not waits and "B est prête" in a[-1] and (cwd / "out").is_dir(): (cwd / "out/review-B.md").write_text("conforme")
if not first and (cwd / "inbox").is_dir():  # H01, H01b: a resumed agent writes its receipt
    (cwd / "review-B.json").write_text(json.dumps({"task": "B", "revision": 2, "verdict": "conforme", "justification": "ok"}))
print(json.dumps({"session_id": sid, "num_turns": 3, "is_error": False, "modelUsage": {"fake": {}}, "result": "ok"}))
