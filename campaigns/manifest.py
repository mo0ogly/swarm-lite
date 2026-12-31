"""Write (or recheck) a campaign run's manifest: what ran, from which code, in which environment.

Usage:
  manifest.py OUT REPO CAMPAIGN KIND N MODEL CLIENT ARMS [BENCH...]   write OUT before the first episode
  manifest.py --recheck OUT REPO [BENCH...]                           at the end: hash again, record drift

Rules (scientific review, 18 Dec 2026):
- A git failure, a missing commit or a non-empty status makes the run dirty ("swarm_lite_dirty": true);
  it is never recorded as clean (analysis scripts keep only clean runs).
- Hashes cover the launchers (run/*.sh), the bench files, every Python module of campaigns/ (including cases/, h01/, p1_09/ that the
  benches import) and the whole lab tree (every file, not only *.py).
- The environment that changes an episode is recorded: series id, flags, P1-09 settings and interpreter,
  bfcl-eval version, P1-09 config hash, OS. Secrets are never recorded (only variable names, never values,
  for keys; URLs are recorded and masked at publication by publish_results.py).
- --recheck compares the hashes at the end with those at the start; any difference sets
  "code_drift": true and marks the run dirty.
"""
import hashlib, json, os, platform, re, subprocess, sys, time
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(repo, *args):
    """stdout of a git command, or None on any error."""
    try:
        r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    except OSError:
        return None
    return r.stdout.strip() if r.returncode == 0 else None


VERSION_LINE = re.compile(r"(?:\S+ )?v?\d+\.\d+\.\d+(?![.\d])")


def version(cmd, *args):
    """The line that states a version ("2.1.354 (Claude Code)", "Python 3.14.4"), else the first line; None when the command fails.

    A wrapper may print its own messages first (replay of ANO-07, 30 Dec 2026: a start-up message was recorded as the client's version)."""
    try:
        r = subprocess.run([cmd, *(args or ("--version",))], capture_output=True, text=True, timeout=60)
        lines = (r.stdout or r.stderr).strip().splitlines()
        return next((x for x in lines if VERSION_LINE.match(x)), lines[0]) if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, IndexError):
        return None


def code_hashes(repo, lab, bench):
    camp = Path(repo) / "campaigns"
    tools = {str(q.relative_to(camp)): sha(q) for q in sorted(camp.rglob("*.py"))
             if not {"__pycache__", ".test-scratch"} & set(q.relative_to(camp).parts)}  # another test's scratch files are not our code
    lab_files = {str(q.relative_to(lab)): sha(q) for q in sorted(Path(lab).rglob("*"))
                 if q.is_file() and "__pycache__" not in q.parts} if Path(lab).is_dir() else {}
    run = {q.name: sha(q) for q in sorted((camp / "run").glob("*.sh"))}
    return {"run_sha256": run, "bench_sha256": {Path(b).name: sha(b) for b in bench}, "tools_sha256": tools, "lab_sha256": lab_files}


def dirty(repo):
    commit, status = git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain")
    return commit, commit is None or status is None or bool(status)


def recheck(out, repo, bench):
    man = json.loads(Path(out).read_text())
    now = code_hashes(repo, man["lab_dir"], bench)
    drift = sorted(k for k in now if now[k] != man.get(k))
    commit, is_dirty = dirty(repo)
    man.update(finished_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), code_drift=bool(drift),
               code_drift_fields=drift, commit_at_end=commit)
    if drift or is_dirty or commit != man.get("swarm_lite_commit"):
        man["swarm_lite_dirty"] = True
    Path(out).write_text(json.dumps(man, ensure_ascii=False, indent=1))


ARM_ENV = ("CAMPAIGN_ISOLATED", "P001_KILL", "P001_SESSION_WAIT", "P001_WITNESS_WINDOW", "P001_PREVIOUS_COMMIT", "P004_PREVIOUS_COMMIT", "P004_NAMED_COMMIT", "P001B_VARIANTS", "D7_VARIANTS",
           "CASE_FULL_TOOLS", "H01_RECEIPT", "H01_SCENARIO", "MAST_CASES", "MAST_MAX_TURNS", "MAST_MAX_SECONDS", "GAP_VARIANTS", "CASE_CLOSED", "CASE_MAX_SECONDS")  # options that change what an episode does


def p109_env():
    py, cfg = os.environ.get("P109_PYTHON"), os.environ.get("P109_CONFIG")
    return {"p109_python": version(py, "--version") if py else None,
            "bfcl_eval_version": version(py, "-I", "-c", "import importlib.metadata as m; print(m.version('bfcl-eval'))") if py else None,
            "p109_config_sha256": sha(cfg) if cfg and Path(cfg).is_file() else None,
            "p109_max_decisions": os.environ.get("P109_MAX_DECISIONS", "6"),
            "p109_temperature": os.environ.get("P109_TEMPERATURE", "0.0"),
            "api_url": os.environ.get("CAMPAIGN_API_URL")}


def main(argv):
    if argv and argv[0] == "--recheck":
        recheck(argv[1], argv[2], argv[3:])
        return
    out, repo, campaign, kind, n, model, client, arms, *bench = argv
    lab = Path(os.environ.get("CAMPAIGN_LAB") or Path(repo) / "integrations" / "continuity-lab")  # the lab actually run
    commit, is_dirty = dirty(repo)
    manifest = {
        "campaign": campaign, "kind": kind, "loops": int(n), "model_requested": model or None,
        "effort_requested": os.environ.get("H01_EFFORT") or None,
        "order_seed": int(os.environ["CAMPAIGN_SEED"]) if os.environ.get("CAMPAIGN_SEED") else None,
        "series_id": os.environ.get("SERIES_ID") or None, "client": client, "lab_dir": str(lab),
        "server_wait_seconds": int(os.environ.get("CAMPAIGN_SERVER_WAIT") or 0) or None,
        "full_tools": os.environ.get("CASE_FULL_TOOLS") == "1",
        "p109_arm_role": (os.environ.get("P109_ARM_ROLE") or "system") if kind == "p1_09" else None,
        "bench_env": {k: os.environ[k] for k in ARM_ENV if k in os.environ},
        "arms": arms.split(), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "swarm_lite_commit": commit, "swarm_lite_dirty": is_dirty,
        **code_hashes(repo, lab, bench),
        "python": platform.python_version(), "platform": platform.platform(),
        "client_version": version(client) if kind != "p1_09" else None,
        "client_base_url": os.environ.get("ANTHROPIC_BASE_URL"),
        **(p109_env() if kind == "p1_09" else {}),
    }
    Path(out).write_text(json.dumps(manifest, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
