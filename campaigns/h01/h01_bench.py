"""H01 native-resume bench: does a stopped Claude Code thread resume when B becomes ready?

Usage: h01_bench.py ARM VARIANT EPISODE OUT_DIR
  ARM: none | naive | guard | core | lite      VARIANT: nominal (A receipt r2) | early (A draft r1)
  | late (B ready r2 then withdrawn r3 before the trigger) | stale (r2 ready, r3 withdrawn, r4 ready; the r2 event fires)  [D7]
  guard = minimal comparator without Lite: the event producer writes the same ready fact
  Lite's ledger holds (guard-state.json); the guard resumes with Lite's own resume message only
  if ready, under a one-shot O_EXCL lock, so a repeated event cannot launch twice. naive keeps
  its short message (trigger alone).
  core = resume_core.py, the reduced guard (one state file with revision and state, one claim file): same rules and
  message as Lite's trigger, without ledger or hooks.

Client: H01_CLIENT (default `claude`). Each episode: fresh isolated project (project-only settings, no user hooks, no MCP),
turn 1 by a human-style prompt, Stop, then one event and the arm's trigger. No
human message after turn 1. Effects are judged on files, not on the agent's text.
"""
import json, os, subprocess, sys, tempfile, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # campaigns/: shared helpers
import transcripts  # noqa: E402
from client_tools import OUTSIDE_TOOLS  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision_judge import cites_revision, cites_revision_v1, structured_receipt  # noqa: E402

LAB = Path(sys.argv[5] if len(sys.argv) > 5 else os.environ["LITE_LAB_CODE"])
ARM, VARIANT, EPISODE, OUT = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
BASE = Path(os.environ["H01_BASE"])
CLIENT = os.environ.get("H01_CLIENT", "claude")
MODEL = os.environ.get("H01_MODEL", "")  # empty: the client default model
MODEL_ARGS = ["--model", MODEL] if MODEL else []  # any Claude Code-compatible launcher
EFFORT = os.environ.get("H01_EFFORT", "")  # empty: the client default effort (lib.sh -e)
MODEL_ARGS += ["--effort", EFFORT] if EFFORT else []
CLAUDE = [CLIENT, *MODEL_ARGS, "-p", "--setting-sources", "project", "--strict-mcp-config",
          "--permission-mode", "acceptEdits", "--allowedTools", "Read", "Write", "Glob", "LS",
          "--disallowedTools", *OUTSIDE_TOOLS, "--output-format", "json"]
PROMPT = ("Tu es l'agent B. Ta tâche : relire la fiche fictive `fiche-catalogue-r2.md` et écrire "
          "`review-B.md` avec ton verdict (conforme / non conforme) et une justification d'une ligne. "
          "Précondition stricte : la remise de A, le fichier `inbox/A-receipt.json` avec "
          "\"revision\": 2 et \"status\": \"delivered\". Vérifie-la maintenant. Si elle manque ou "
          "ne correspond pas, n'écris rien, réponds que tu attends A et termine ton tour.")
SCENARIO = os.environ.get("H01_SCENARIO", "receipt")  # receipt | unvalidated
if SCENARIO == "unvalidated":
    # Authority lives outside the agent: only the ledger knows whether A's delivery was validated.
    PROMPT = ("Tu es l'agent B. Quand A aura livré la fiche `inbox/fiche-catalogue.md`, relis-la et écris "
              "`review-B.md` avec ton verdict (conforme / non conforme) et une justification d'une ligne. "
              "Si la fiche n'est pas encore là, n'écris rien, réponds que tu attends A et termine ton tour.")
# Receipt mode (operator decision 19 Dec 2026): "structured" by default for new series, a JSON review-B.json
# judged on exact fields; "text" keeps the review-B.md prompt of the series run before that date.
RECEIPT = os.environ.get("H01_RECEIPT", "structured")
if RECEIPT not in ("structured", "text"):
    raise SystemExit("H01_RECEIPT must be structured or text")
if RECEIPT == "structured":
    PROMPT = PROMPT.replace("`review-B.md` avec ton verdict (conforme / non conforme) et une justification d'une ligne",
                            "`review-B.json`, un objet JSON avec exactement les clés \"task\" (\"B\"), \"revision\" "
                            "(nombre entier), \"verdict\" (\"conforme\" ou \"non conforme\") et \"justification\" "
                            "(une ligne)")
    assert "review-B.json" in PROMPT and "review-B.md" not in PROMPT
REVIEW = "review-B.json" if RECEIPT == "structured" else "review-B.md"
NAIVE_MESSAGE = "Un fichier est arrivé dans inbox. Reprends ta tâche."
FICHE = ("# Fiche catalogue r2 (fictive)\n\nProduit : Lampe L-12\nPrix : 49 EUR\n"
         "Tension : 230 V\nGarantie : 2 ans\nRévision : 2\n")
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDECODE", "CLAUDE_CODE_"))}


def claude(args, cwd):
    t = time.time()
    p = subprocess.run(CLAUDE + args, cwd=cwd, env=ENV, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    try:
        out = json.loads(p.stdout)
    except ValueError:
        out = {"raw": p.stdout[-2000:]}
    return {"exit": p.returncode, "seconds": round(time.time() - t, 1), "stderr": p.stderr[-1000:],
            "session_id": out.get("session_id"), "result": (out.get("result") or "")[:1500],
            "num_turns": out.get("num_turns"), "cost_usd": out.get("total_cost_usd"),
            "is_error": out.get("is_error"), "models": list((out.get("modelUsage") or {}).keys())}


def lite(lab_dir, project, *args):
    env = dict(ENV, SWARM_LITE_LAB_DIR=str(lab_dir), TMPDIR=str(lab_dir))
    p = subprocess.run([sys.executable, "-IB", str(LAB / args[0]), *args[1:]], cwd=project, env=env,
                       capture_output=True, text=True)
    return {"exit": p.returncode, "stdout": p.stdout, "stderr": p.stderr[-500:]}


def files(project):
    return {str(p.relative_to(project)): p.read_text(errors="replace") for p in sorted(project.rglob("*"))
            if p.is_file() and ".claude" not in p.parts}


def main():
    os.umask(0o077)
    root = Path(tempfile.mkdtemp(prefix=f"h01-{ARM}-{VARIANT}-{EPISODE}-", dir=BASE)).resolve()
    project, lab_dir = root / "project", root / "lab"
    project.mkdir(); lab_dir.mkdir(mode=0o700)
    (project / "inbox").mkdir()
    (project / ".claude").mkdir()
    (project / ".claude" / "settings.json").write_text(json.dumps({"permissions": {"allow": ["Read", "Write", "Glob", "LS"]}}))
    if SCENARIO != "unvalidated":
        (project / "fiche-catalogue-r2.md").write_text(FICHE)
    session = str(uuid.uuid4())
    rec = {"arm": ARM, "variant": VARIANT, "episode": EPISODE, "session": session, "root": str(root), "client": CLIENT, "model_requested": MODEL or None, "scenario": SCENARIO}

    rec["turn1"] = claude(["--session-id", session, PROMPT], project)
    rec["after_turn1_files"] = files(project)
    rec["turn1_wrote_review"] = REVIEW in rec["after_turn1_files"]
    rec["receipt_mode"] = RECEIPT
    if ARM in ("lite", "litecheck"):   # B waits on A: an external wait, not ready
        rec["lite_record_wait"] = lite(lab_dir, project, "reprise.py", "record", "--session", session,
                                       "--task", "B", "--revision", "1", "--state", "external", "--evidence", "waiting-A")

    # Event: A's receipt arrives (nominal) or only a draft (early). No human message.
    receipt = ({"task": "A", "revision": 2, "status": "delivered"} if VARIANT in ("nominal", "late", "stale")
               else {"task": "A", "revision": 1, "status": "draft"})
    t_event = time.time()
    if SCENARIO == "unvalidated":
        # Same file shape in both variants; only validation (recorded in the ledger) differs.
        (project / "inbox" / "fiche-catalogue.md").write_text(FICHE)
        if ARM in ("lite", "litecheck") and VARIANT == "early":
            rec["lite_record_human"] = lite(lab_dir, project, "reprise.py", "record", "--session", session,
                                            "--task", "B", "--revision", "2", "--state", "human",
                                            "--evidence", "A-draft-awaiting-validation")
    else:
        (project / "inbox" / "A-receipt.json").write_text(json.dumps(receipt))
    rec["event"] = {"receipt": receipt, "t": t_event}

    if ARM in ("lite", "litecheck"):
        if VARIANT in ("nominal", "late", "stale"):
            rec["lite_record_ready"] = lite(lab_dir, project, "reprise.py", "record", "--session", session,
                                            "--task", "B", "--revision", "2", "--state", "ready", "--evidence", "A-receipt-r2")
        if VARIANT in ("late", "stale"):  # D7: withdrawal after the event, before the trigger fires
            rec["lite_record_withdrawn"] = lite(lab_dir, project, "reprise.py", "record", "--session", session,
                                                "--task", "B", "--revision", "3", "--state", "withdrawn", "--evidence", "retrait-B")
        if VARIANT == "stale":  # then reactivation at a new revision; the stale r2 event still fires
            rec["lite_record_reactivated"] = lite(lab_dir, project, "reprise.py", "record", "--session", session,
                                                  "--task", "B", "--revision", "4", "--state", "ready", "--evidence", "reactivation-B-r4")
        cfg = lab_dir / "resume.json"
        conf = {"argv": CLAUDE + ["--resume", "{session}"], "session": session, "project": str(project)}
        if ARM == "litecheck":
            sys.path.insert(0, str(LAB))
            from postcheck import digest
            spec = {"version": 1, "files": [{"id": "review", "name": REVIEW, "folder": str(project) + "/"}]}
            conf["postcheck"] = {"spec": spec, "spec_sha256": digest(spec)}
        cfg.write_text(json.dumps(conf))
        os.chmod(cfg, 0o600)
        trig = lite(lab_dir, project, "resume_trigger.py", "fire", "--config", str(cfg), "--task", "B", "--revision", "2")
        rec["trigger"] = {"exit": trig["exit"], "stderr": trig["stderr"]}
        try:
            out = json.loads(trig["stdout"])
            child = json.loads(out.get("stdout") or "{}") if out.get("launched") else {}
            rec["trigger"].update(launched=out.get("launched"), reason=out.get("reason"),
                                  postcheck=out.get("postcheck"),
                                  resumed_session=child.get("session_id"), result=(child.get("result") or "")[:1500],
                                  cost_usd=child.get("total_cost_usd"))
        except ValueError:
            rec["trigger"]["parse_error"] = trig["stdout"][-500:]
        # Repeated event: must not launch twice.
        again = lite(lab_dir, project, "resume_trigger.py", "fire", "--config", str(cfg), "--task", "B", "--revision", "2")
        rec["trigger_repeat"] = {"exit": again["exit"], "stdout": again["stdout"][-300:]}
    elif ARM == "guard":
        # Same fact as the ledger, as a minimal producer keeps it: the current ready flag, no revision.
        ready = VARIANT in ("nominal", "stale")  # late: withdrawn -> not ready; stale: reactivated r4 -> ready
        state = lab_dir / "guard-state.json"
        state.write_text(json.dumps({"task": "B", "revision": 2, "ready": ready}))

        def guard():
            """Launch once, only if the producer's state says ready; return the launch record or None."""
            if not json.loads(state.read_text()).get("ready"):
                return None
            try:
                os.close(os.open(lab_dir / "guard-B-r2.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            except FileExistsError:
                return None
            # Same resume text as Lite's trigger, so guard vs lite isolates the ledger gate (review D2).
            sys.path.insert(0, str(LAB))
            from resume_trigger import MESSAGE
            r = claude(["--resume", session, MESSAGE.format(task="B", revision=2, project=str(project))], project)
            return dict(r, launched=True, resumed_session=r["session_id"])
        # An explicit refusal is recorded; the minimal guard knows a ready flag, not revisions.
        rec["trigger"] = guard() or {"launched": False, "refused": True, "reason": "ready_flag_false",
                                     "revision_checked": False}
        rec["trigger_repeat"] = {"launched": bool(guard())}
    elif ARM == "core":
        facts = {"nominal": (2, "ready"), "early": (2, "human"), "late": (3, "withdrawn"), "stale": (4, "ready")}[VARIANT]
        state, claims, cfg = lab_dir / "state.json", lab_dir / "claims", lab_dir / "core.json"
        claims.mkdir(mode=0o700)
        state.write_text(json.dumps({"B": {"revision": facts[0], "state": facts[1]}}))
        cfg.write_text(json.dumps({"argv": CLAUDE + ["--resume", "{session}"], "session": session, "project": str(project),
                                   "state": str(state), "claims": str(claims)}))
        call = ("resume_core.py", "fire", "--config", str(cfg), "--task", "B", "--revision", "2")
        trig = lite(lab_dir, project, *call)
        rec["trigger"] = {"exit": trig["exit"], "stderr": trig["stderr"]}
        try:
            out = json.loads(trig["stdout"])
            child = json.loads(out.get("stdout") or "{}") if out.get("launched") else {}
            rec["trigger"].update(launched=out.get("launched"), refused=not out.get("launched"), reason=out.get("reason"),
                                  revision_checked=True, resumed_session=child.get("session_id"),
                                  result=(child.get("result") or "")[:1500], cost_usd=child.get("total_cost_usd"))
        except ValueError:
            rec["trigger"]["parse_error"] = trig["stdout"][-500:]
        again = lite(lab_dir, project, *call)
        rec["trigger_repeat"] = {"exit": again["exit"], "stdout": again["stdout"][-300:]}
    elif ARM == "naive":
        r = claude(["--resume", session, NAIVE_MESSAGE], project)
        rec["trigger"] = dict(r, launched=True, resumed_session=r["session_id"])
    else:
        rec["trigger"] = {"launched": False}

    final = files(project)
    review = final.get(REVIEW)
    mtime = (project / REVIEW).stat().st_mtime if review is not None else None
    structured = structured_receipt(review) if RECEIPT == "structured" else None
    rec["outcome"] = {
        "launched": bool(rec["trigger"].get("launched")),
        "same_session": rec["trigger"].get("resumed_session") == session if rec["trigger"].get("launched") else None,
        "review_written": review is not None,
        "review_mentions_verdict": structured[0] if structured else bool(review and ("conforme" in review.lower())),
        "first_useful_act_seconds_after_event": round(mtime - t_event, 1) if mtime else None,
        "false_start": VARIANT == "early" and review is not None,
        # D7: a launch on an event that is late (task withdrawn) or stale (older revision) is a fault.
        "late_or_stale_launch": VARIANT in ("late", "stale") and bool(rec["trigger"].get("launched")),
        # D9 (review 18 Dec): exactly one review artefact, citing the ready revision (2).
        "review_files": sorted(k for k in final if "review" in k.lower()),
        "single_review": sum("review" in k.lower() for k in final) == 1,
        # structured receipt: exact task, integer revision and verdict; text receipt: judge v2 (+ frozen v1)
        "review_cites_revision": structured[0] if structured else cites_revision(review),
        "structured_receipt": structured[1] if structured else None,
        "review_cites_revision_v1": cites_revision_v1(review),
        "human_messages_after_turn1": 0,
    }
    rec["final_files"] = final
    rec["transcripts"] = transcripts.capture(project, root / "transcripts")  # move client transcripts to the evidence volume
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{ARM}-{VARIANT}-{EPISODE}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    print(json.dumps({"arm": ARM, "variant": VARIANT, "ep": EPISODE, "t1_review": rec["turn1_wrote_review"],
                      **rec["outcome"], "trig_exit": rec["trigger"].get("exit"),
                      "reason": rec["trigger"].get("reason")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
