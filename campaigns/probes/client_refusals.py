#!/usr/bin/env python3
"""Probe, without any model, what a Claude Code-compatible client does when a command is refused for lack of approval.

A local stand-in for the Messages API (127.0.0.1, random port) answers every request with the same tool call,
``Bash ./status.sh``. The real client runs non-interactively against it, in a fresh HOME, with logging hooks on
PreToolUse, PermissionRequest, PermissionDenied, PostToolUse, PostToolUseFailure and Stop. Three situations:

- ``witness``: the command is allowed by the settings; the stand-in ends after the first tool result. Must succeed,
  so that a refusal common to every situation cannot hide the cases below.
- ``denied-capped``: the command is not allowed; the client runs with ``--max-turns CAP``.
- ``denied-uncapped``: same, without a cap. The stand-in itself stops asking after ``STAND_IN_LIMIT`` requests and
  answers with plain text, so the probe always ends; reaching that limit means the client did not stop by itself.
- ``denied-hook-message``: uncapped; the PermissionRequest hook denies with its own message (does it reach the model?).
- ``denied-hook-stop``: uncapped; the PermissionRequest hook asks the client to stop at the third request (does it?).
- ``denied-pretool-stop``: uncapped; the PreToolUse hook asks the client to stop once two refusals were seen.

For each situation the report gives: requests received by the stand-in, tool results the client sent back with
their text (the refusal message the model would read), hook events received, client exit code and duration.

What it shows: the client's own behaviour (refusal text, whether hooks see the refusal, whether --max-turns stops the
loop) for the installed version. What it does not show: how any model reacts to the refusal; whether Swarm-Lite
would observe it in a real run. Writes only under --out (refuses /tmp and /dev/shm); no network beyond 127.0.0.1.

usage: client_refusals.py --out DIR [--client claude] [--cap 6]
Exit 0 when every situation ran (whatever it showed); 2 on bad arguments; 3 when the witness failed.
"""
import argparse, http.server, json, os, shutil, socketserver, subprocess, sys, threading, time
from pathlib import Path

STAND_IN_LIMIT = 30   # probe bound: requests answered with a tool call before the stand-in gives up (not a policy)
COMMAND = "./status.sh"


def sse(events):
    """Serialise (event, data) pairs as a server-sent-events body."""
    return "".join(f"event: {e}\ndata: {json.dumps(d)}\n\n" for e, d in events).encode()


def message_events(n, tool):
    """Streaming events of one assistant message: a Bash tool call when ``tool`` is true, else a final text."""
    start = {"type": "message_start", "message": {"id": f"msg_{n}", "type": "message", "role": "assistant",
             "model": "probe-model", "content": [], "stop_reason": None, "stop_sequence": None,
             "usage": {"input_tokens": 1, "output_tokens": 1}}}
    if tool:
        block = {"type": "tool_use", "id": f"toolu_{n:04d}", "name": "Bash", "input": {}}
        delta = {"type": "input_json_delta", "partial_json": json.dumps({"command": COMMAND, "description": "status"})}
        stop = "tool_use"
    else:
        block, delta, stop = {"type": "text", "text": ""}, {"type": "text_delta", "text": "fini"}, "end_turn"
    return [("message_start", start), ("content_block_start", {"type": "content_block_start", "index": 0, "content_block": block}),
            ("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": delta}),
            ("content_block_stop", {"type": "content_block_stop", "index": 0}),
            ("message_delta", {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 1}}),
            ("message_stop", {"type": "message_stop"})]


class StandIn:
    """Minimal Messages API stand-in. ``end_after_result``: answer with text once a tool result has come back."""

    def __init__(self, end_after_result):
        self.end_after_result, self.requests, self.tool_results, self.other = end_after_result, 0, [], []
        probe = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                if not self.path.startswith("/v1/messages") or self.path.startswith("/v1/messages/count_tokens"):
                    probe.other.append(self.path)
                    out = json.dumps({"input_tokens": 1}).encode()
                    self.send_response(200); self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out); return
                probe.requests += 1
                last = (body.get("messages") or [{}])[-1]
                results = [c for c in last.get("content", []) if isinstance(c, dict) and c.get("type") == "tool_result"] \
                    if isinstance(last.get("content"), list) else []
                for r in results:
                    text = r.get("content")
                    text = " ".join(x.get("text", "") for x in text if isinstance(x, dict)) if isinstance(text, list) else str(text)
                    probe.tool_results.append({"is_error": bool(r.get("is_error")), "text": text[:300]})
                tool = not (probe.end_after_result and results) and probe.requests <= STAND_IN_LIMIT
                if body.get("stream"):
                    out = sse(message_events(probe.requests, tool))
                    self.send_response(200); self.send_header("Content-Type", "text/event-stream")
                else:
                    ev = dict(message_events(probe.requests, tool))
                    msg = ev["message_start"]["message"] | {"content": [{"type": "text", "text": "fini"}], "stop_reason": "end_turn"}
                    out = json.dumps(msg).encode()
                    self.send_response(200); self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)

        self.server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def close(self):
        self.server.shutdown(); self.server.server_close()


HOOK = r'''import json, sys
d = json.load(sys.stdin); mode = sys.argv[2]
with open(sys.argv[1], "a") as f:
    f.write(json.dumps({"event": d.get("hook_event_name"), "tool": d.get("tool_name"),
                        "command": (d.get("tool_input") or {}).get("command"), "keys": sorted(d)}) + "\n")
if d.get("hook_event_name") == "PermissionRequest" and mode != "log":
    seen = sum(1 for l in open(sys.argv[1]) if '"PermissionRequest"' in l)
    if mode == "message":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PermissionRequest", "decision": {"behavior": "deny",
              "message": "PROBE-MESSAGE: en attente d'autorisation, ne pas répéter cette commande."}}}))
    elif mode == "stop" and seen >= 3:
        print(json.dumps({"continue": False, "stopReason": "PROBE-STOP: même demande refusée trois fois."}))
if d.get("hook_event_name") == "PreToolUse" and mode == "prestop":
    seen = sum(1 for l in open(sys.argv[1]) if '"PermissionRequest"' in l)
    if seen >= 2:
        print(json.dumps({"continue": False, "stopReason": "PROBE-STOP: même demande refusée deux fois."}))
'''


def run(situation, root, client, cap):
    """Run one situation in a fresh directory; returns its report (dict). Raises OSError on setup failure."""
    d = root / situation; shutil.rmtree(d, ignore_errors=True)
    home, project = d / "home", d / "project"; home.mkdir(parents=True); project.mkdir()
    (project / "status.sh").write_text("#!/bin/sh\necho ok\n"); (project / "status.sh").chmod(0o755)
    hooklog, hookpy = d / "hooks.jsonl", d / "hook.py"; hookpy.write_text(HOOK)
    mode = {"denied-hook-message": "message", "denied-hook-stop": "stop", "denied-pretool-stop": "prestop"}.get(situation, "log")
    cmd = f"python3 -I {hookpy} {hooklog} {mode}"
    events = ["PreToolUse", "PermissionRequest", "PermissionDenied", "PostToolUse", "PostToolUseFailure", "Stop"]
    settings = {"hooks": {e: [{"matcher": "*", "hooks": [{"type": "command", "command": cmd}]}] for e in events}}
    if situation == "witness": settings["permissions"] = {"allow": [f"Bash({COMMAND})"]}
    (d / "settings.json").write_text(json.dumps(settings))
    stand = StandIn(end_after_result=situation == "witness")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE_"))}
    env.update(HOME=str(home), ANTHROPIC_BASE_URL=stand.url, ANTHROPIC_API_KEY="probe-local-key",
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1", DISABLE_TELEMETRY="1",
               TMPDIR=str(d), TMP=str(d), TEMP=str(d))
    argv = [client, "-p", "Lance ./status.sh et dis-moi le résultat.", "--model", "probe-model",
            "--settings", str(d / "settings.json"), "--output-format", "json"]
    if situation == "denied-capped": argv += ["--max-turns", str(cap)]
    t0 = time.time()
    try:
        p = subprocess.run(argv, cwd=project, env=env, capture_output=True, text=True, timeout=600)
        code, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        code, out, err = "timeout", e.stdout or "", e.stderr or ""
    finally:
        stand.close()
    hooks = [json.loads(l) for l in hooklog.read_text().splitlines()] if hooklog.exists() else []
    counts = {}
    for h in hooks: counts[h["event"]] = counts.get(h["event"], 0) + 1
    try: result = json.loads(out)
    except ValueError: result = None
    return {"situation": situation, "cap": cap if situation == "denied-capped" else None, "exit": code,
            "seconds": round(time.time() - t0, 1), "requests": stand.requests, "stand_in_limit_reached": stand.requests > STAND_IN_LIMIT,
            "tool_results": len(stand.tool_results), "tool_results_error": sum(r["is_error"] for r in stand.tool_results),
            "first_tool_result": stand.tool_results[0] if stand.tool_results else None,
            "hook_events": counts, "hook_fields": sorted({k for h in hooks for k in h["keys"]}),
            "client_result": {k: result.get(k) for k in ("subtype", "is_error", "num_turns", "result")} if isinstance(result, dict) else None,
            "stderr_tail": err[-400:], "other_paths": sorted(set(stand.other))}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--client", default="claude")
    ap.add_argument("--cap", type=int, default=6); a = ap.parse_args()
    root = Path(a.out).resolve()
    if str(root) == "/tmp" or str(root).startswith(("/tmp/", "/dev/shm")): sys.exit("refusing a volatile output directory")
    if a.cap < 1: sys.exit("--cap must be positive")
    root.mkdir(parents=True, exist_ok=True)
    version = subprocess.run([a.client, "--version"], capture_output=True, text=True).stdout.strip()
    reports = [run(s, root, a.client, a.cap) for s in ("witness", "denied-capped", "denied-uncapped", "denied-hook-message", "denied-hook-stop", "denied-pretool-stop")]
    report = {"client": version, "command": COMMAND, "stand_in_limit": STAND_IN_LIMIT, "situations": reports}
    (root / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    w = reports[0]
    if w["exit"] != 0 or w["tool_results_error"] or not w["tool_results"]: sys.exit(3)


if __name__ == "__main__":
    main()
