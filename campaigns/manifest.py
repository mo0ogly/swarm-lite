"""Write the reproducibility manifest of one campaign run.

Args: OUT REPO CAMPAIGN KIND N MODEL CLIENT ARMS BENCH_FILE...
Records the Swarm-Lite commit and dirty state, SHA-256 of the bench scripts and of
the continuity-lab sources, model, client, loops, arms, UTC start and tool versions.
No secrets or environment values are recorded.
"""
import hashlib, json, os, platform, subprocess, sys, time
from pathlib import Path

out, repo, campaign, kind, n, model, client, arms, *bench = sys.argv[1:]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def version(cmd):
    try:
        r = subprocess.run([cmd, "--version"], capture_output=True, text=True, timeout=60)
        return (r.stdout or r.stderr).strip().splitlines()[0] if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, IndexError):
        return None


lab = Path(os.environ.get("CAMPAIGN_LAB") or Path(repo) / "integrations" / "continuity-lab")  # the lab actually run
manifest = {
    "campaign": campaign, "kind": kind, "loops": int(n), "model_requested": model or None, "effort_requested": os.environ.get("H01_EFFORT") or None,
    "order_seed": int(os.environ["CAMPAIGN_SEED"]) if os.environ.get("CAMPAIGN_SEED") else None, "client": client,
    "lab_dir": str(lab),
    "full_tools": os.environ.get("CASE_FULL_TOOLS") == "1",
    "p109_arm_role": (os.environ.get("P109_ARM_ROLE") or "system") if kind == "p1_09" else None,
    "arms": arms.split(), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "swarm_lite_commit": git("rev-parse", "HEAD"), "swarm_lite_dirty": bool(git("status", "--porcelain")),
    "bench_sha256": {Path(b).name: sha(b) for b in bench},
    "tools_sha256": {q.name: sha(q) for q in sorted((Path(repo) / "campaigns").glob("*.py"))},  # shared helpers
    "lab_sha256": {p.name: sha(p) for p in sorted(lab.glob("*.py"))},
    "python": platform.python_version(), "client_version": version(client) if kind != "p1_09" else None,
}
Path(out).write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
