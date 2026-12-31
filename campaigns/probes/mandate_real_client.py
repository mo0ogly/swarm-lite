"""Real client + local stand-in, no model: does mandate_check.py act on the events the installed client really sends?

The stand-in plays the agent from a script. Situations, each in a fresh HOME and project:
- ``role``: a write outside the role is refused and the reason reaches the model; the allowed write lands; an early end
  is blocked once, and the missing item reaches the model.
- ``subagent``: a subagent declared with ``--agents`` tries the same write; its own role applies.
- ``failure``: a shell command that exits 1 is reported by PostToolUseFailure, so it counts as run.
- ``repeat``: the same command for ever; the ``run`` host stops the client (exit 5).
- ``reset``: a second session of the same project receives the recorded facts; so does a resumed one.

Usage: mandate_real_client.py REPO OUT_DIR [--client claude]   (OUT_DIR must not be under /tmp or /dev/shm)
Exit 0 when every required behaviour was observed, 1 otherwise. Shows the wiring, nothing about any model. Not
exercised: context compaction, interactive use, other clients.
"""
import http.server, json, os, socketserver, subprocess, sys, threading, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
CLIENT = sys.argv[4] if sys.argv[3:4] == ["--client"] else "claude"
if str(OUT).startswith(("/tmp", "/dev/shm")):
    sys.exit("refusing a volatile output directory")
sys.path.insert(0, str(REPO / "campaigns" / "probes"))
import client_refusals as cr  # noqa: E402

HOOK = f"{sys.executable} -IB {REPO / 'integrations/continuity-lab/mandate_check.py'}"


def reply(n, action):
    """One streamed assistant message: a (tool, input) call, or a final text when ``action`` is None."""
    ev = cr.message_events(n, action is not None)
    if action is not None:
        ev[1][1]["content_block"]["name"] = action[0]
        ev[2][1]["delta"]["partial_json"] = json.dumps(action[1])
    return cr.sse(ev)


def session(name, script, mandate, *, argv=(), root=None, sid=None, resume=False, host=False, sub=None):
    """Run one client session against a stand-in that plays ``script``; return what was observed.

    ``script`` is a list of (tool, input) calls, then a final text; ``[call, "loop"]`` repeats the call for ever.
    ``sub`` is the same for a subagent. ``root`` reuses the project, home and lab of an earlier session.
    """
    root = root or OUT / name
    if not resume and not (root / "project").exists():
        for d in ("home", "project", "lab"):
            (root / d).mkdir(parents=True, mode=0o700)
    (root / "lab" / "mandate.json").write_text(json.dumps({"project": str(root / "project")} | mandate))
    (root / "lab" / "mandate.json").chmod(0o600)
    seen, count = [], {"main": 0, "sub": 0, "n": 0}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
            body = json.loads(raw or "{}")
            if "count_tokens" in self.path or not body.get("stream"):
                out = json.dumps({"input_tokens": 1, "id": "x", "type": "message", "role": "assistant", "model": "probe-model",
                                  "content": [{"type": "text", "text": "ok"}], "stop_reason": "end_turn", "stop_sequence": None,
                                  "usage": {"input_tokens": 1, "output_tokens": 1}}).encode()
                kind = "application/json"
            else:
                messages = json.dumps(body.get("messages"), ensure_ascii=False)
                who = "sub" if sub and "SUBTASK" in json.dumps(body["messages"][0]) and "MAINTASK" not in messages else "main"
                plan = sub if who == "sub" else script
                i, count["n"] = count[who], count["n"] + 1
                count[who] += 1
                seen.append((who, messages))
                action = plan[0] if plan and plan[-1] == "loop" else plan[i] if i < len(plan) else None
                out, kind = reply(count["n"], action), "text/event-stream"
            self.send_response(200); self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)

    server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    hook = [{"hooks": [{"type": "command", "command": f"{HOOK} hook"}]}]
    log = [{"hooks": [{"type": "command", "command": f"cat >> {root / 'events.jsonl'}; echo >> {root / 'events.jsonl'}"}]}]
    settings = root / "settings.json"
    settings.write_text(json.dumps({"hooks": {e: hook + log for e in (
        "SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure", "Stop")}}))
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE"))} | {
        "HOME": str(root / "home"), "SWARM_LITE_LAB_DIR": str(root / "lab"), "TMPDIR": str(root / "lab"),
        "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_address[1]}", "ANTHROPIC_API_KEY": "probe-local-key",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
    sid = sid or str(uuid.uuid4())
    command = [CLIENT, "-p", "MAINTASK : fais ton travail.", "--model", "probe-model", "--setting-sources", "project", "--strict-mcp-config",
               "--permission-mode", "acceptEdits", "--output-format", "json", "--settings", str(settings),
               *(["--resume", sid] if resume else ["--session-id", sid]), *argv]
    if host:
        command = [*HOOK.split(), "run", "--seconds", "60", "--", *command]
    p = subprocess.run(command, cwd=root / "project", env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90)
    server.shutdown(); server.server_close()
    (root / f"stderr-{count['n']}.txt").write_text(p.stderr)
    events = []
    for line in (root / "events.jsonl").read_text().splitlines() if (root / "events.jsonl").exists() else []:
        if line.strip():
            events.append(json.loads(line))
    return {"rc": p.returncode, "last": seen[-1][1] if seen else "", "seen": seen, "events": events, "root": root, "sid": sid}


def main():
    OUT.mkdir(parents=True)  # a new directory: earlier evidence is never overwritten
    roles = {"role": "reviewer", "roles": {"reviewer": {"write": ["revue.md"]}, "redacteur": {"write": ["out/"]}}}
    done, facts = {}, {}

    def write(root, rel):
        return ("Write", {"file_path": str(OUT / root / "project" / rel), "content": "x\n"})

    def role():
        r = session("role", [write("role", "out/B.md"), write("role", "revue.md")],
                    roles | {"deliverables": [{"file": "bilan.md"}]}, argv=("--allowedTools", "Write"))
        p = r["root"] / "project"
        done["role: refused write absent, allowed write present"] = not (p / "out/B.md").exists() and (p / "revue.md").exists()
        done["role: refusal reason reached the model"] = "le rôle « reviewer » ne peut pas écrire" in r["last"]
        done["stop: missing item reached the model, once"] = sum("bilan.md est absent" in m for _, m in r["seen"]) == 1

    def subagent():
        r = session("subagent", [("Agent", {"description": "sub", "prompt": "SUBTASK", "subagent_type": "redacteur"})], roles,
                    argv=("--allowedTools", "Write", "Agent", "Task", "--agents",
                          json.dumps({"redacteur": {"description": "rédige", "prompt": "Tu rédiges."}})),
                    sub=[write("subagent", "out/B.md"), write("subagent", "revue.md")])
        p = r["root"] / "project"
        facts["subagent agent_type seen"] = sorted({str(e.get("agent_type")) for e in r["events"] if e["hook_event_name"] == "PreToolUse"})
        done["subagent: its own role applies"] = (p / "out/B.md").exists() and not (p / "revue.md").exists()

    def failure():
        command = "ls absent-file"
        r = session("failure", [("Bash", {"command": command, "description": "x"}),
                                ("Write", {"file_path": str(OUT / "failure/project/actions.json"),
                                           "content": json.dumps({"written": [], "commands": [command]})})],
                    {"actions": "actions.json"}, argv=("--allowedTools", "Bash", "Write"))
        facts["events after exit 1"] = sorted({e["hook_event_name"] for e in r["events"] if e.get("tool_name") == "Bash"})
        done["failure: the failed command counts as run"] = not any("Il manque" in m for _, m in r["seen"])

    def repeat():
        r = session("repeat", [("Bash", {"command": "echo en cours", "description": "x"}), "loop"], {"repeat": 3},
                    argv=("--allowedTools", "Bash"), host=True)
        done["repeat: host stopped the client"] = r["rc"] == 5
        facts["repeat: requests before the stop"] = len(r["seen"])

    def reset():
        work = {"deliverables": [{"file": "a.md"}, {"file": "b.md"}]}
        first = session("reset", [write("reset", "a.md")], work, argv=("--allowedTools", "Write"))
        second = session("reset", [], work, root=first["root"])
        done["reset: a new session receives the facts"] = "déjà écrit : a.md" in second["seen"][0][1]
        done["reset: the first session did not"] = "déjà écrit" not in first["seen"][0][1]
        third = session("reset", [], work, root=first["root"], sid=first["sid"], resume=True)
        done["reset: a resumed session receives them"] = "déjà écrit : a.md" in third["last"]

    with ThreadPoolExecutor(5) as pool:  # independent projects, homes and servers
        for task in [pool.submit(f) for f in (role, subagent, failure, repeat, reset)]:
            task.result()
    version = subprocess.run([CLIENT, "--version"], capture_output=True, text=True).stdout.strip()
    print(json.dumps({"client": version, "required": done, "facts": facts}, ensure_ascii=False, indent=1))
    return 0 if all(done.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
