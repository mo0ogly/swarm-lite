"""Rehearsal of an outage with the real client and no model: a local stand-in answers "fini", goes down after the first episode,
then comes back. With the launcher option -w, the campaign must wait and lose no episode.

Usage: server_check_dry.py REPO OUT_DIR [--client claude] [--closed]     (new OUT_DIR, not under /tmp or /dev/shm). Exit 0 when it does.
--closed asks the questions through closed_client.py (Linux, bubblewrap); the H02 bench itself needs the open client.
Down means HTTP 500, as a relay that has lost its model. Says nothing about a real model's delays.
"""
import http.server
import json
import os
from pathlib import Path
import socketserver
import subprocess
import sys
import threading
import time

REPO, OUT, REST = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3:]
CLIENT = REST[REST.index("--client") + 1] if "--client" in REST else "claude"
sys.path[:0] = [str(REPO / "campaigns" / "probes"), str(REPO / "campaigns")]
import client_refusals as cr  # noqa: E402
import server_check  # noqa: E402

DOWN_SECONDS = 25
state = {"down": False, "refused": 0, "n": 0}


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        state["n"] += 1
        if state["down"]:
            state["refused"] += 1
            code, kind, out = 500, "application/json", b'{"type":"error","error":{"type":"api_error","message":"no model"}}'
        elif json.loads(raw or b"{}").get("stream"):
            code, kind, out = 200, "text/event-stream", cr.sse(cr.message_events(state["n"], False))
        else:
            code, kind, out = 200, "application/json", b'{"input_tokens": 1}'
        self.send_response(code); self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)


def main():
    if any(OUT.is_relative_to(v) for v in ("/tmp", "/dev/shm")):
        sys.exit("OUT_DIR must be durable")
    OUT.mkdir(parents=True); (OUT / "home").mkdir()
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler)
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE"))} | {
        "HOME": str(OUT / "home"), "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{s.server_address[1]}", "ANTHROPIC_API_KEY": "probe-local-key",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1", "CAMPAIGN_PROBE_TIMEOUT": "10", "CAMPAIGN_PROBE_PAUSE": "1"}
    ok = True
    if "--closed" in REST:  # two questions through the closed client, up then down
        os.environ.clear(); os.environ.update(env | {"CLOSED_REAL_CLIENT": CLIENT})
        closed = []
        for state["down"] in (False, True):
            closed.append(server_check.ask(str(REPO / "campaigns/closed_client.py"), "probe-model", "", str(OUT), 10))
        state["down"] = False
        ok = closed[0] is None and closed[1] is not None
        print("closed client, up then down:", closed)
    p = subprocess.Popen(["bash", str(REPO / "campaigns/run/H02.sh"), "-n", "3", "-s", "1", "-a", "temoin", "-m", "probe-model",
                          "-c", CLIENT, "-o", str(OUT / "results"), "-w", "300"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def outage():  # starts as soon as the first record is written
        while p.poll() is None and not list(OUT.glob("results/H02/*/episodes/*.json")):
            time.sleep(0.05)
        state["down"] = True; time.sleep(DOWN_SECONDS); state["down"] = False
    threading.Thread(target=outage, daemon=True).start()
    said = p.communicate()[0]
    run = next(OUT.glob("results/H02/*"))
    log = [json.loads(line) for line in (run / "server.jsonl").read_text().splitlines()]
    eps = [json.loads(f.read_text()) for f in (run / "episodes").glob("*.json")]
    healthy = [all(r["exit"] == 0 and not r.get("is_error") for r in e.get("runs", [{"exit": 1}])) for e in eps]
    for line in log:
        print(line)
    ok = ok and p.returncode == 0 and healthy == [True] * 3 and state["refused"] > 0 and any(not x["answered"] for x in log)
    print(f"{'ok' if ok else 'FAILED'}: exit {p.returncode}, {sum(healthy)}/3 episodes healthy, {state['refused']} requests refused during the outage")
    if not ok:
        print(said[-1500:])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
