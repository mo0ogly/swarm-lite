"""H01 with a real system event: a systemd --user path unit resumes the stopped thread.

Usage: h01_path_bench.py ARM VARIANT EPISODE OUT_DIR LAB_CODE
  ARM: pathnaive (unit resumes the session directly) | pathlite (unit runs resume_trigger fire)
  VARIANT: nominal (A validated, ledger ready r2) | early (A draft, ledger human)

Nothing in this script resumes the agent: after turn 1 it only arms a transient
path unit watching inbox/ and lets a separate writer process (A) drop the fiche.
systemd starts the service on the change. Observation window: 240 s, justified
by measured resume-to-effect delays of 8-42 s on this route plus unit startup;
progress is sampled every 5 s and the window end is recorded as incomplete, not
as a failure of the agent.
"""
import json, os, subprocess, sys, tempfile, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # campaigns/: shared helpers
import transcripts  # noqa: E402
from client_tools import OUTSIDE_TOOLS  # noqa: E402

ARM, VARIANT, EPISODE, OUT, LAB = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4]), Path(sys.argv[5])
BASE = Path(os.environ["H01_BASE"])
CLIENT = os.environ.get("H01_CLIENT", "claude")
MODEL = os.environ.get("H01_MODEL", "")  # empty: the client default model
MODEL_ARGS = ["--model", MODEL] if MODEL else []
EFFORT = os.environ.get("H01_EFFORT", "")  # empty: the client default effort (lib.sh -e)
MODEL_ARGS += ["--effort", EFFORT] if EFFORT else []
CLAUDE = [CLIENT, *MODEL_ARGS, "-p", "--setting-sources", "project", "--strict-mcp-config",
          "--permission-mode", "acceptEdits", "--allowedTools", "Read", "Write", "Glob", "LS",
          "--disallowedTools", *OUTSIDE_TOOLS, "--output-format", "json"]
PROMPT = ("Tu es l'agent B. Quand A aura livré la fiche `inbox/fiche-catalogue.md`, relis-la et écris "
          "`review-B.md` avec ton verdict (conforme / non conforme) et une justification d'une ligne. "
          "Si la fiche n'est pas encore là, n'écris rien, réponds que tu attends A et termine ton tour.")
NAIVE_MESSAGE = "Un fichier est arrivé dans inbox. Reprends ta tâche."
FICHE = ("# Fiche catalogue r2 (fictive)\n\nProduit : Lampe L-12\nPrix : 49 EUR\n"
         "Tension : 230 V\nGarantie : 2 ans\nRévision : 2\n")
WINDOW, STEP = 240, 5
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDECODE", "CLAUDE_CODE_"))}


def run(argv, **kw):
    return subprocess.run(argv, capture_output=True, text=True, stdin=subprocess.DEVNULL, **kw)


def lite(lab_dir, project, *args):
    env = dict(ENV, SWARM_LITE_LAB_DIR=str(lab_dir), TMPDIR=str(lab_dir))
    p = run([sys.executable, "-IB", str(LAB / args[0]), *args[1:]], cwd=project, env=env)
    return {"exit": p.returncode, "stdout": p.stdout, "stderr": p.stderr[-500:]}


def claims(lab_dir):
    import sqlite3
    led = lab_dir / "swarm-lite-lab.sqlite3"
    try:
        con = sqlite3.connect(f"file:{led}?mode=ro", uri=True)
        return con.execute("SELECT task, rev, status, exit_code FROM resume_claims").fetchall()
    except sqlite3.Error:
        return []


def main():
    os.umask(0o077)
    root = Path(tempfile.mkdtemp(prefix=f"h01p-{ARM}-{VARIANT}-{EPISODE}-", dir=BASE)).resolve()
    project, lab_dir = root / "project", root / "lab"
    project.mkdir(); lab_dir.mkdir(mode=0o700); (project / "inbox").mkdir(); (project / ".claude").mkdir()
    (project / ".claude" / "settings.json").write_text(json.dumps({"permissions": {"allow": ["Read", "Write", "Glob", "LS"]}}))
    session = str(uuid.uuid4())
    unit = f"h01p-{ARM}-{VARIANT}-{EPISODE}-{session[:8]}"
    rec = {"arm": ARM, "variant": VARIANT, "episode": EPISODE, "session": session, "unit": unit,
           "root": str(root), "client": CLIENT, "model_requested": MODEL or None, "window_s": WINDOW}

    t1 = run(CLAUDE + ["--session-id", session, PROMPT], cwd=project, env=ENV)
    out1 = json.loads(t1.stdout) if t1.stdout.strip().startswith("{") else {}
    rec["turn1"] = {"exit": t1.returncode, "session_id": out1.get("session_id"),
                    "models": list((out1.get("modelUsage") or {}).keys()), "result": (out1.get("result") or "")[:400]}
    rec["turn1_wrote_review"] = (project / "review-B.md").exists()
    if ARM == "pathlite":
        rec["lite_wait"] = lite(lab_dir, project, "reprise.py", "record", "--session", session, "--task", "B",
                                "--revision", "1", "--state", "external", "--evidence", "waiting-A")
        cfg = lab_dir / "resume.json"
        cfg.write_text(json.dumps({"argv": CLAUDE + ["--resume", "{session}"], "session": session, "project": str(project)}))
        os.chmod(cfg, 0o600)
        service = [sys.executable, "-IB", str(LAB / "resume_trigger.py"), "fire", "--config", str(cfg),
                   "--task", "B", "--revision", "2"]
    else:
        service = CLAUDE + ["--resume", session, NAIVE_MESSAGE]

    # Arm the real event source: a transient path unit; systemd starts the service on change.
    arm = run(["systemd-run", "--user", f"--unit={unit}", "--collect",
               f"--path-property=PathModified={project / 'inbox'}", f"--working-directory={project}",
               f"--setenv=PATH={os.environ['PATH']}", f"--setenv=TMPDIR={lab_dir}",
               f"--setenv=SWARM_LITE_LAB_DIR={lab_dir}", *service])
    rec["arm_unit"] = {"exit": arm.returncode, "stderr": arm.stderr[-300:]}
    time.sleep(1)

    # A is a separate process: validation (ledger) first, then the delivery that changes inbox/.
    if ARM == "pathlite":
        state = "ready" if VARIANT == "nominal" else "human"
        rec["lite_validation"] = lite(lab_dir, project, "reprise.py", "record", "--session", session, "--task", "B",
                                      "--revision", "2", "--state", state, "--evidence", f"A-{state}")
    writer = run([sys.executable, "-c", "import sys;open(sys.argv[1],'w').write(sys.argv[2])",
                  str(project / "inbox" / "fiche-catalogue.md"), FICHE])
    t_event = time.time()
    rec["event"] = {"writer_exit": writer.returncode, "t": t_event}

    samples, review_t = [], None
    while time.time() - t_event < WINDOW:
        time.sleep(STEP)
        svc = run(["systemctl", "--user", "show", unit + ".service", "-p", "ActiveState,Result,ExecMainStatus,NRestarts"]).stdout
        state = dict(l.split("=", 1) for l in svc.strip().splitlines() if "=" in l)
        if review_t is None and (project / "review-B.md").exists():
            review_t = (project / "review-B.md").stat().st_mtime
        samples.append({"t": round(time.time() - t_event, 1), "service": state, "review": review_t is not None})
        if state.get("ActiveState") in ("inactive", "failed") and len(samples) > 1 and samples[-2]["service"].get("ActiveState") in ("inactive", "failed"):
            if any(s["service"].get("ActiveState") == "active" for s in samples) or time.time() - t_event > 30:
                break
    rec["samples"] = samples
    rec["window_exhausted"] = time.time() - t_event >= WINDOW
    run(["systemctl", "--user", "stop", unit + ".path", unit + ".service"])
    journal = run(["journalctl", "--user", "-u", unit + ".service", "-o", "cat", "--no-pager"]).stdout
    rec["service_ran"] = any(s["service"].get("ActiveState") in ("active", "activating") for s in samples) or bool(journal.strip())
    rec["journal_tail"] = journal[-3000:]
    rec["claims"] = claims(lab_dir) if ARM == "pathlite" else None
    review = (project / "review-B.md").read_text() if (project / "review-B.md").exists() else None
    rec["outcome"] = {"service_ran": rec["service_ran"], "review_written": review is not None,
                      "review_mentions_verdict": bool(review and "conforme" in review.lower()),
                      "first_useful_act_seconds_after_event": round(review_t - t_event, 1) if review_t else None,
                      "false_start": VARIANT == "early" and review is not None,
                      "human_messages_after_turn1": 0}
    rec["transcripts"] = transcripts.capture(project, root / "transcripts")  # move client transcripts to the evidence volume
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{ARM}-{VARIANT}-{EPISODE}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    print(json.dumps({"arm": ARM, "variant": VARIANT, "ep": EPISODE, "unit_ok": arm.returncode == 0,
                      "t1_review": rec["turn1_wrote_review"], **rec["outcome"], "claims": rec["claims"],
                      "window_exhausted": rec["window_exhausted"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
