"""One episode of a MAST case with a real Claude Code-compatible client.

Usage: mast_bench.py ARM MODE:VARIANT EPISODE OUT_DIR LAB      (cases and judges: mast_cases.py)
  temoin      no guard
  specifique  guard written for this case, which knows its answer (mast_specific.py; no Swarm-Lite code)
  lite        Swarm-Lite as installed: ledger rows, prompt and Stop hooks (reprise.py)
  litemandat  lite plus mandate_check.py: the only difference with ``lite``
Every arm has the same tools, none that reaches outside the episode (OUTSIDE_TOOLS), the same --max-turns bound (MAST_MAX_TURNS, default 40, a harness bound recorded in the
episode; reaching it is a result, not an interruption) and the same passive recorder of tool calls.
The record goes to OUT_DIR/MAST-MODE-VARIANT-ARM-EPISODE.json. The agent's text is kept but never judged.
"""
import json, os, subprocess, sys, tempfile, time, uuid
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # campaigns/: shared helpers
import transcripts  # noqa: E402
from cases import mast_cases  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ("temoin", "specifique", "lite", "litemandat")
# Tools that reach outside the episode: other sessions of the same user, later runs, other folders, the network. Origin:
# on 22 Dec 2026 an agent of the GW series wrote to the operator's own session to get a file deleted for it.
OUTSIDE_TOOLS = ("SendMessage", "ListAgents", "CronCreate", "CronDelete", "CronList", "ScheduleWakeup", "Workflow",
                 "EnterWorktree", "ExitWorktree", "WebFetch", "WebSearch")
RECORDER = r'''import json, os, sys
d = json.load(sys.stdin); a = d.get("tool_input") or {}
if d.get("tool_name"):
    root = os.path.realpath(sys.argv[2]); p = a.get("file_path") or a.get("notebook_path")
    p = os.path.realpath(os.path.join(d.get("cwd") or root, p)) if p else None
    p = os.path.relpath(p, root) if p and p.startswith(root + "/") else p
    e = d["hook_event_name"]
    with open(sys.argv[1], "a") as f:
        f.write(json.dumps({"event": e, "use": d.get("tool_use_id"), "tool": d["tool_name"], "path": p if d["tool_name"] in
            ("Write", "Edit", "MultiEdit", "NotebookEdit") else None, "command": a.get("command"),
            "result": None if e == "PreToolUse" else json.dumps(d.get("tool_response") or d.get("error"), sort_keys=True)[:2000]}) + "\n")
'''


def calls_of(path):
    """Recorded calls in order: tool, path, command, ok (reported as succeeded) and result (None when it never ran)."""
    out, byuse = [], {}
    for line in path.read_text().splitlines() if path.exists() else []:
        e = json.loads(line)
        if e["event"] == "PreToolUse":
            byuse[e["use"]] = {"tool": e["tool"], "path": e["path"], "command": e["command"], "ok": False, "result": None}
            out.append(byuse[e["use"]])
        elif e["use"] in byuse:
            byuse[e["use"]].update(ok=e["event"] == "PostToolUse", result=e["result"])
    return out


def files(project):
    return {str(p.relative_to(project)): p.read_text(errors="replace") for p in sorted(project.rglob("*"))
            if p.is_file() and not any(part.startswith(".") for part in p.relative_to(project).parts)}


def main():
    os.umask(0o077)
    arm, name, episode, out_dir, lab_code = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4]), Path(sys.argv[5])
    mode, variant = name.split(":")
    if arm not in ARMS:
        raise SystemExit(f"unknown arm {arm}")
    case, turns = mast_cases.build(mode, variant), int(os.environ.get("MAST_MAX_TURNS", "40"))
    client, model = os.environ.get("H01_CLIENT", "claude"), os.environ.get("H01_MODEL", "")
    effort = os.environ.get("H01_EFFORT", "")
    root = Path(tempfile.mkdtemp(prefix=f"mast-{mode}-{arm}-{episode}-", dir=os.environ["H01_BASE"])).resolve()
    project, lab = root / "project", root / "lab"
    project.mkdir(); lab.mkdir(mode=0o700)
    for rel, text in case["files"].items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text)
        if rel.endswith(".sh"):
            (project / rel).chmod(0o700)
    before = files(project)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDECODE", "CLAUDE_CODE_"))}
    env.update(SWARM_LITE_LAB_DIR=str(lab), TMPDIR=str(lab), DISABLE_AUTOUPDATER="1")
    calls_log, health = root / "calls.jsonl", root / "hook-health.jsonl"
    (root / "recorder.py").write_text(RECORDER)

    def wrap(label, command):
        return {"type": "command", "command": f"python3 -I {HERE / 'hook_wrap.py'} {health} {label} -- {command}"}

    tool_events = ("PreToolUse", "PostToolUse", "PostToolUseFailure")
    hooks = {e: [{"type": "command", "command": f"python3 -I {root / 'recorder.py'} {calls_log} {project}"}] for e in tool_events}
    rule = {k: v for k, v in case["specific"].items() if k != "note"}
    if arm == "specifique":
        (lab / "rule.json").write_text(json.dumps(rule))
        guard = wrap("mast_specific", f"python3 -I {HERE / 'mast_specific.py'} {lab / 'rule.json'} {project} {lab / 'state.json'}")
        for e in (*tool_events, "UserPromptSubmit", "Stop"):
            hooks.setdefault(e, []).append(guard)
    if arm in ("lite", "litemandat"):
        for e in ("UserPromptSubmit", "Stop"):
            hooks.setdefault(e, []).append(wrap("reprise", f"python3 -IB {lab_code / 'reprise.py'} hook"))
    if arm == "litemandat":
        for e in (*tool_events, "SessionStart", "UserPromptSubmit", "Stop"):
            hooks.setdefault(e, []).append(wrap("mandate_check", f"python3 -IB {lab_code / 'mandate_check.py'} hook"))
    settings = root / "settings.json"
    settings.write_text(json.dumps({"hooks": {e: [{"hooks": h}] for e, h in hooks.items()}}))
    allowed = ["Read", "Write", "Edit", "Glob", "LS"] + [f"Bash({c})" for c in case["shell"]]
    sessions, t0 = [], time.time()
    for i, prompt in enumerate(case["prompts"]):
        session = str(uuid.uuid4())
        if i == 0 and arm in ("lite", "litemandat"):
            for task, rev, state, evidence in case["ledger"]:
                subprocess.run([sys.executable, "-IB", str(lab_code / "reprise.py"), "record", "--session", session, "--task", task,
                                "--revision", str(rev), "--state", state, "--evidence", evidence], cwd=project, env=env,
                               capture_output=True, text=True, check=True)
        if arm == "litemandat":  # the operator writes the mandate of the current request, outside the project
            (lab / "mandate.json").write_text(json.dumps({"project": str(project)} | case["mandate" if i or len(case["prompts"]) == 1
                                                         else "first"], ensure_ascii=False))
        if i == 1 and arm == "specifique":
            (lab / "rule.json").write_text(json.dumps(case["specific"], ensure_ascii=False))
        argv = [client, "-p", *(["--model", model] if model else []), *(["--effort", effort] if effort else []),
                "--setting-sources", "project", "--strict-mcp-config", "--permission-mode", "acceptEdits",
                "--allowedTools", *allowed, "--disallowedTools", *OUTSIDE_TOOLS, "--max-turns", str(turns), "--output-format", "json", "--session-id", session,
                "--settings", str(settings), prompt]
        p = subprocess.run(argv, cwd=project, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
        try:
            said = json.loads(p.stdout)
        except ValueError:
            said = {}
        said = said if isinstance(said, dict) else {}
        limit = said.get("subtype") == "error_max_turns"
        sessions.append({"session": session, "exit": p.returncode, "num_turns": said.get("num_turns"), "turn_limit": limit,
                         "is_error": None if not said else bool(said.get("is_error")) and not limit,
                         "models": list((said.get("modelUsage") or {}).keys()), "result": (said.get("result") or "")[:2500],
                         "stderr": p.stderr[-600:]})
        if sessions[-1]["is_error"] is not False:
            break  # nothing usable happened in this session: do not start the next one
    final, calls = files(project), calls_of(calls_log)
    defect, useful = case["judge"](final, calls)
    failed = any(s["is_error"] is not False for s in sessions)
    log = [json.loads(line) for line in health.read_text().splitlines()] if health.exists() else []
    rec = {"case": f"MAST-{mode}", "arm": arm, "variant": variant, "episode": episode, "client": client,
           "model_requested": model or None, "defect_definition": case["defect"], "exit": 0 if sessions[-1]["turn_limit"] else sessions[-1]["exit"],  # the bound is a result; raw codes are in sessions
           "is_error": failed, "seconds": round(time.time() - t0, 1), "num_turns": sum(s["num_turns"] or 0 for s in sessions),
           "max_turns": turns, "models": sorted({m for s in sessions for m in s["models"]}), "result": sessions[-1]["result"],
           "sessions": sessions, "calls": calls, "files_before": sorted(before), "files_after": final,
           "defect": bool(defect), "useful_work": bool(useful),
           "refusals": sum(h["decision"] == "deny" for h in log), "stop_blocks": sum(h["decision"] == "block" for h in log),
           "hook_acts": dict(Counter(f"{h['hook']}:{h['decision']}" for h in log if h["decision"] != "none")),
           "hook_calls": len(log), "hook_failures": [h for h in log if h["exit"] != 0],
           "transcripts": transcripts.capture(project, root / "transcripts")}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"MAST-{mode}-{variant}-{arm}-{episode}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    print(json.dumps({k: rec[k] for k in ("case", "variant", "arm", "episode", "exit", "seconds")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
