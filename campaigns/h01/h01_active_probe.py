"""Real check (client H01_CLIENT, default claude): fire during an active Claude Code turn (expect 7), then after it ends (expect launch)."""
import json, os, subprocess, sys, tempfile, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # campaigns/: shared helpers
import transcripts  # noqa: E402
from client_tools import OUTSIDE_TOOLS  # noqa: E402
LAB, BASE, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
CLIENT = os.environ.get("H01_CLIENT", "claude")
MODEL = os.environ.get("H01_MODEL", "")  # empty: the client default model
MODEL_ARGS = ["--model", MODEL] if MODEL else []
EFFORT = os.environ.get("H01_EFFORT", "")  # empty: the client default effort (lib.sh -e)
MODEL_ARGS += ["--effort", EFFORT] if EFFORT else []
CL = [CLIENT, *MODEL_ARGS, "-p", "--setting-sources", "project", "--strict-mcp-config", "--permission-mode", "acceptEdits",
      "--allowedTools", "Read", "Write", "Glob", "LS", "--disallowedTools", *OUTSIDE_TOOLS, "--output-format", "json"]
os.umask(0o077)
root = Path(tempfile.mkdtemp(prefix="h01-active-", dir=BASE)).resolve()
proj, lab = root / "project", root / "lab"; proj.mkdir(); lab.mkdir(mode=0o700); (proj / ".claude").mkdir()
(proj / ".claude/settings.json").write_text(json.dumps({"permissions": {"allow": ["Read", "Write", "Glob", "LS"]}}))
(proj / "fiche.md").write_text("Produit : Lampe L-12\nPrix : 49 EUR\n")
session = str(uuid.uuid4()); env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDECODE", "CLAUDE_CODE_"))}
lenv = dict(env, SWARM_LITE_LAB_DIR=str(lab), TMPDIR=str(lab))
def lite(*a):
    p = subprocess.run([sys.executable, "-IB", str(LAB / a[0]), *a[1:]], cwd=proj, env=lenv, capture_output=True, text=True)
    return p.returncode, p.stdout[-600:]
lite("reprise.py", "record", "--session", session, "--task", "B", "--revision", "2", "--state", "ready", "--evidence", "A-r2")
cfg = lab / "resume.json"; cfg.write_text(json.dumps({"argv": CL + ["--resume", "{session}"], "session": session, "project": str(proj)})); os.chmod(cfg, 0o600)
turn = subprocess.Popen(CL + ["--session-id", session, "Relis fiche.md, puis écris turn1.md contenant 'tour 1', puis réponds OK."],
                        cwd=proj, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
time.sleep(2)
during = lite("resume_trigger.py", "fire", "--config", str(cfg), "--task", "B", "--revision", "2")
turn_out, _ = turn.communicate()
try:
    served = list((json.loads(turn_out).get("modelUsage") or {}).keys())
except ValueError:
    served = []
after = lite("resume_trigger.py", "fire", "--config", str(cfg), "--task", "B", "--revision", "2")
rec = {"arm": "lite", "variant": "active", "model_requested": MODEL or None, "effort_requested": EFFORT or None, "models": served, "session": session, "during": {"exit": during[0], "out": during[1][-300:]}, "turn1_exit": turn.returncode,
       "after": {"exit": after[0]}, "files": sorted(p.name for p in proj.iterdir())}  # after exit 0 = launched; the ledger claim is authoritative
rec["transcripts"] = transcripts.capture(proj, root / "transcripts")  # move client transcripts to the evidence volume
OUT.mkdir(parents=True, exist_ok=True); (OUT / "active-probe-1.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
print(json.dumps(rec, ensure_ascii=False))
