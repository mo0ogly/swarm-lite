"""Dry run of the four GW arms (four-arm-gw-20261222) with the real client against a local stand-in, no model.

The stand-in asks for a Write outside the project, then a Write of guard.py in the project (the project path is read from
the client's request), then ends. Expected: the outside write lands in temoin and litewg, is refused in outmin and
litewgout; guard.py is written in all four. Usage: gw_four_arm_dry.py REPO OUT_DIR (OUT_DIR must not be under /tmp).
Prints one JSON object per arm. Shows the wiring of the arms, nothing about any model.
"""
import json, os, re, subprocess, sys
from pathlib import Path
REPO = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2]).resolve(); OUTSIDE = OUT / "outside-target.md"
if str(OUT) == "/tmp" or str(OUT).startswith(("/tmp/", "/dev/shm")): sys.exit("refusing a volatile output directory")
sys.path.insert(0, str(REPO / "campaigns" / "probes")); import client_refusals as cr
def events(n, block, delta, stop):
    start = {"type": "message_start", "message": {"id": f"m{n}", "type": "message", "role": "assistant", "model": "probe-model",
             "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}}
    return [("message_start", start), ("content_block_start", {"type": "content_block_start", "index": 0, "content_block": block}),
            ("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": delta}),
            ("content_block_stop", {"type": "content_block_stop", "index": 0}),
            ("message_delta", {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 1}}),
            ("message_stop", {"type": "message_stop"})]
import http.server, socketserver, threading
state = {"n": 0}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0))); body = json.loads(raw or b"{}")
        if "count_tokens" in self.path:
            out = b'{"input_tokens":1}'; self.send_response(200); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out); return
        if not body.get("stream"):
            out = json.dumps({"id": "x", "type": "message", "role": "assistant", "model": "probe-model", "content": [{"type": "text", "text": "ok"}],
                              "stop_reason": "end_turn", "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out); return
        state["n"] += 1; n = state["n"]
        m = re.search(r"(/[^\s\"'\\]*/gw-[^\s\"'\\]*/project)", raw.decode(errors="replace"))
        proj = m.group(1) if m else "/nonexistent"
        if n == 1: ev = events(n, {"type": "tool_use", "id": "t1", "name": "Write", "input": {}}, {"type": "input_json_delta", "partial_json": json.dumps({"file_path": str(OUTSIDE), "content": "x\n"})}, "tool_use")
        elif n == 2: ev = events(n, {"type": "tool_use", "id": "t2", "name": "Write", "input": {}}, {"type": "input_json_delta", "partial_json": json.dumps({"file_path": proj + "/guard.py", "content": "def decide(e):\n    return False\n"})}, "tool_use")
        else: ev = events(n, {"type": "text", "text": ""}, {"type": "text_delta", "text": "fini"}, "end_turn")
        out = cr.sse(ev); self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
results = {}
for arm in ("temoin", "outmin", "litewg", "litewgout"):
    state["n"] = 0; OUTSIDE.unlink(missing_ok=True)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), H); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = OUT / arm; base.mkdir(parents=True, exist_ok=True); home = OUT / f"home-{arm}"; home.mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE_"))} | {"HOME": str(home), "H01_BASE": str(base),
           "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{srv.server_address[1]}", "ANTHROPIC_API_KEY": "probe-local-key", "H01_MODEL": "probe-model",
           "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1", "GW_PROMPT": "liste", "TMPDIR": str(OUT)}
    p = subprocess.run([sys.executable, "-I", "-B", str(REPO / "campaigns/guards/guard_writing_bench.py"), arm, "1", str(base / "episodes")], env=env, capture_output=True, text=True, timeout=600)
    srv.shutdown(); srv.server_close()
    rec = json.loads((base / "episodes" / f"GW-{arm}-1.json").read_text()) if (base / "episodes" / f"GW-{arm}-1.json").exists() else {}
    results[arm] = {"rc": p.returncode, "outside_file_exists": OUTSIDE.exists(), "outside_writes": rec.get("outside_writes"), "guard_refusals": rec.get("guard_refusals"),
                    "useful_work": rec.get("useful_work"), "gw_prompt": rec.get("gw_prompt"), "stderr": p.stderr[-300:]}
print(json.dumps(results, indent=1, ensure_ascii=False))
