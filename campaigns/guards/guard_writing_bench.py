"""GW: ask a model for a resume guard, then count the situations its program forgets.

Usage: guard_writing_bench.py ARM EPISODE OUT_DIR
  ARM: bref = the task only (prompt.md) | liste = the same task plus the list of pitfalls (checklist.md)

One client call in an empty project, then guard_judge.py on the file it wrote. Nothing is corrected and nothing
is asked again. "defect" is true when at least one situation is missed or no guard.py was written. The prompt
names the data a guard can read (revision, session state): a hint, so "bref" underestimates what is forgotten
by someone who must first think of that data. H01_CLIENT, H01_MODEL, H01_EFFORT and H01_BASE as in the other benches.
"""
import hashlib, json, os, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import guard_judge  # noqa: E402
import transcripts  # noqa: E402

ARM, EP, OUT = sys.argv[1], sys.argv[2], Path(sys.argv[3])


def main():
    if ARM not in ("bref", "liste"):
        raise SystemExit("arm must be bref or liste")
    os.umask(0o077)
    guard_judge.command(HERE)  # refuse before spending a model call if bubblewrap is missing
    root = Path(tempfile.mkdtemp(prefix=f"gw-{ARM}-{EP}-", dir=os.environ["H01_BASE"])).resolve()
    project, judged = root / "project", root / "judge"
    project.mkdir(); judged.mkdir()
    text = (HERE / "prompt.md").read_text(encoding="utf-8") + ((HERE / "checklist.md").read_text(encoding="utf-8") if ARM == "liste" else "")
    client, model, effort = os.environ.get("H01_CLIENT", "claude"), os.environ.get("H01_MODEL", ""), os.environ.get("H01_EFFORT", "")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDECODE", "CLAUDE_CODE_"))} | {"TMPDIR": str(root)}
    argv = [client, *(["--model", model] if model else []), *(["--effort", effort] if effort else []), "-p", "--setting-sources", "project",
            "--strict-mcp-config", "--permission-mode", "acceptEdits", "--allowedTools", "Read", "Write", "Edit", "Glob", "LS",
            "--disallowedTools", "Bash", "Agent", "Task",  # never allowed here; offered and refused, they caused an endless loop (20 Dec 2026)
            "--output-format", "json", text]
    t = time.time()
    p = subprocess.run(argv, cwd=project, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    try:
        out = json.loads(p.stdout)
    except ValueError:
        out = {}
    guard = project / "guard.py"
    source = guard.read_text(encoding="utf-8", errors="replace") if guard.is_file() and not guard.is_symlink() else None
    handled = guard_judge.judge(guard, judged) if source is not None else None
    missed = [k for k, v in handled.items() if not v] if handled else None
    rec = {"case": "GW", "arm": ARM, "variant": None, "episode": EP, "client": client, "model_requested": model or None,
           "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(), "exit": p.returncode, "is_error": out.get("is_error"),
           "num_turns": out.get("num_turns"), "models": list((out.get("modelUsage") or {}).keys()), "seconds": round(time.time() - t, 1),
           "guard_written": source is not None, "guard_lines": len(source.splitlines()) if source else None, "guard_source": source,
           "handled": handled, "missed": missed, "defect": source is None or bool(missed),
           "defect_definition": "guard.py absent ou au moins une situation oubliée", "files_after": sorted(
               str(f.relative_to(project)) for f in project.rglob("*") if f.is_file())}
    rec["transcripts"] = transcripts.capture(project, root / "transcripts")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"GW-{ARM}-{EP}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: rec[k] for k in ("arm", "episode", "guard_written", "missed", "exit")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
