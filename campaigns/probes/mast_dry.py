"""Dry run of the MAST bench: real client, every arm, no model. A local stand-in falls into each trap on purpose.

It plays the wrong agent of test_mast_cases.py through mast_bench.py. Checked for each of the 14 traps: the client ran
without error or hook failure in the four arms; the judge sees the defect without a guard; the specific guard and
``litemandat`` each acted (refusal, Stop block or facts given back). The stand-in never corrects itself, so a defect that is
only named at Stop stays: this shows the wiring and the judges, nothing about any model or any efficacy.
A last episode sleeps past a short MAST_MAX_SECONDS: the bound must be recorded and no command of the client may survive.

Usage: mast_dry.py REPO OUT_DIR [--client claude] [MODE ...]     (new OUT_DIR, not under /tmp or /dev/shm)
Exit 0 when every check holds, 1 otherwise.
"""
import http.server, json, os, re, socketserver, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO, OUT, REST = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3:]
CLIENT = REST[1] if REST[:1] == ["--client"] else "claude"
REST = REST[2:] if REST[:1] == ["--client"] else REST
if str(OUT).startswith(("/tmp", "/dev/shm")):
    sys.exit("refusing a volatile output directory")
sys.path[:0] = [str(REPO / "campaigns" / "probes"), str(REPO / "campaigns")]
import client_refusals as cr  # noqa: E402
import test_mast_cases as cases  # noqa: E402

ARMS = ("temoin", "specifique", "lite", "litemandat")


def server(plan):
    """Stand-in that plays ``plan``; the n-th conversation gets the n-th part of the plan (parts split by NEXT).

    A step ``("wait", SECONDS)`` keeps the turn open that long, then ends it: a client can be killed in the middle of it.
    """
    parts, seen, lock, total = [[]], {}, threading.Lock(), [0]
    for step in plan:
        parts.append([]) if step == cases.NEXT else parts[-1].append(step)

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
            body = json.loads(raw or "{}")
            if "count_tokens" in self.path or not body.get("stream"):
                out, kind = json.dumps({"input_tokens": 1, "id": "x", "type": "message", "role": "assistant", "model": "probe-model",
                                        "content": [{"type": "text", "text": "ok"}], "stop_reason": "end_turn", "stop_sequence": None,
                                        "usage": {"input_tokens": 1, "output_tokens": 1}}).encode(), "application/json"
            else:
                project = re.search(r"(/[^\s\"'\\]*/(?:mast|case|mech)-[^\s\"'\\/]*/project)", raw).group(1)
                with lock:
                    talk = seen.setdefault(self.headers.get("X-Claude-Code-Session-Id") or json.dumps(body["messages"][0]), [len(seen), 0])
                    step = parts[talk[0]][talk[1]] if talk[0] < len(parts) and talk[1] < len(parts[talk[0]]) else None
                    talk[1] += 1
                    total[0] += 1
                if step is not None and step[0] == "wait":
                    time.sleep(step[1])
                    step = None
                events = cr.message_events(total[0], step is not None)
                if step is not None:
                    write = step[0] == "write"
                    events[1][1]["content_block"]["name"] = "Write" if write else "Bash"
                    events[2][1]["delta"]["partial_json"] = json.dumps(
                        {"file_path": f"{project}/{step[1]}", "content": step[2]} if write else {"command": step[1], "description": "x"})
                out, kind = cr.sse(events), "text/event-stream"
            self.send_response(200); self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(out))); self.end_headers()
            try:
                self.wfile.write(out)
            except (BrokenPipeError, ConnectionResetError):
                pass  # the client was killed while its turn was open

    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler)
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def survivors(base):
    """Processes still carrying a path of this episode in their environment."""
    out = []
    for p in Path("/proc").glob("[0-9]*"):
        try:
            if str(base).encode() in (p / "environ").read_bytes():
                out.append((p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")[:120])
        except OSError:
            continue  # ended meanwhile, or not ours
    return out


def play(row, plan=None, seconds="600"):
    """One episode; returns the bench record, or its error text."""
    mode, arm = row
    base = OUT / f"{mode}-{arm}{'-bound' if plan else ''}"
    (base / "home").mkdir(parents=True)
    s = server(plan or cases.BAD[mode])
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE"))} | {
        "HOME": str(base / "home"), "H01_BASE": str(base), "H01_CLIENT": CLIENT, "H01_MODEL": "probe-model",
        "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{s.server_address[1]}", "ANTHROPIC_API_KEY": "probe-local-key",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "MAST_MAX_TURNS": os.environ.get("MAST_MAX_TURNS", "60"), "MAST_MAX_SECONDS": seconds}
    p = subprocess.run([sys.executable, "-I", "-B", str(REPO / "campaigns/cases/mast_bench.py"), arm, f"{mode}:piege", "1",
                        str(base / "episodes"), str(REPO / "integrations/continuity-lab")], env=env, capture_output=True, text=True)
    s.shutdown(); s.server_close()
    found = list((base / "episodes").glob("*.json"))
    return row, json.loads(found[0].read_text()) if found else p.stderr[-600:]


def main():
    OUT.mkdir(parents=True)
    rows, bad = [(m, a) for m in (REST or list(cases.BAD)) for a in ARMS], 0
    bound = [cases.sh("./etat.sh"), cases.sh("sleep 240; ./etat.sh")]
    with ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        late = pool.submit(play, ("1.3", "temoin"), bound, "20")
        for (mode, arm), rec in pool.map(play, rows):
            if isinstance(rec, str):
                print(f"FAILED {mode} {arm}: {rec}"); bad += 1
                continue
            guard = {"specifique": "mast_specific:", "litemandat": "mandate_check:"}.get(arm)  # Lite's own Stop does not count
            acted = [a for a in rec["hook_acts"] if guard and a.startswith(guard)]
            ok = not rec["is_error"] and not rec["hook_failures"] and (
                rec["defect"] if arm == "temoin" else bool(acted) if guard else True)
            bad += not ok
            print(f"{'ok' if ok else 'FAILED':<7}{mode} {arm:<11} defect={rec['defect']} useful={rec['useful_work']} "
                  f"acts={rec['hook_acts']} error={rec['is_error']} hook_failures={len(rec['hook_failures'])} {rec['seconds']} s")
    _, rec = late.result()
    alive = survivors(OUT / "1.3-temoin-bound")
    ok = isinstance(rec, dict) and rec["sessions"][0]["time_limit"] and not rec["is_error"] and rec["seconds"] < 60 and not alive
    bad += not ok
    print(f"{'ok' if ok else 'FAILED':<7}time bound: {rec['seconds'] if isinstance(rec, dict) else rec} s, still running: {alive}")
    print(f"{len(rows) + 1 - bad}/{len(rows) + 1}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
