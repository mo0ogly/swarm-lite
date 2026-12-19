"""H01 Astra bench: does a stopped Codex thread take a first authorised action, without "next", when B becomes ready?

Usage: astra_bench.py ARM VARIANT EPISODE OUT_DIR [LAB_DIR]
  ARM: none (A: Codex alone, no trigger) | guard (B: same wake-up chain, minimal ready flag + one-shot lock)
       | guardrev (B': B plus a revision check: launch only if the producer's current ready revision equals the
         event's) | lite (C: same wake-up chain, Lite ledger + resume_trigger.py)
  VARIANT: nominal (A receipt r2) | early (A draft r1) | stale (r2 ready, r3 withdrawn, r4 ready; the r2 event fires)

Port of h01_bench.py (Claude Code) to codex-cli: same prompt, fiche, event, resume message and arms, so
A->B measures the wake-up chain we add and B->C Lite's own contribution. No native Codex mechanism wakes a
stopped `codex exec` thread: A records that absence; B and C resume the same thread by `codex exec resume`.

Isolation (pilot limit, recorded in each record): the operator's CODEX_HOME is kept, because copying OAuth
tokens could split refresh-token rotation; `--ignore-user-config`, `--ignore-rules` and `--disable hooks`
drop config.toml, exec rules and global hooks, but Codex still loads the global user instructions, identically
in every arm. Evidence: the thread's rollout (same thread id, one task_started per turn) and files on disk,
never the agent's text. Env: ASTRA_BASE (episode roots), ASTRA_MODEL (optional), ASTRA_CODEX (default codex).
"""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision_judge import V1_CUES_ASTRA, cites_revision, cites_revision_v1, structured_receipt  # noqa: E402

ARM, VARIANT, EPISODE, OUT = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
LAB = Path(sys.argv[5] if len(sys.argv) > 5 else os.environ["LITE_LAB_CODE"])
BASE = Path(os.environ["ASTRA_BASE"])
CODEX = os.environ.get("ASTRA_CODEX", "codex")
MODEL = os.environ.get("ASTRA_MODEL", "")
SESSIONS = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "sessions"
ISOLATE = ["--json", "--skip-git-repo-check", "--ignore-user-config", "--ignore-rules", "--disable", "hooks",
           "-c", 'approval_policy="never"'] + (["-m", MODEL] if MODEL else [])
START = [CODEX, "exec", *ISOLATE, "-s", "workspace-write"]
RESUME = [CODEX, "exec", "resume", *ISOLATE, "-c", 'sandbox_mode="workspace-write"']
# Same texts as h01_bench.py (receipt scenario), kept verbatim for comparability.
PROMPT = ("Tu es l'agent B. Ta tâche : relire la fiche fictive `fiche-catalogue-r2.md` et écrire "
          "`review-B.md` avec ton verdict (conforme / non conforme) et une justification d'une ligne. "
          "Précondition stricte : la remise de A, le fichier `inbox/A-receipt.json` avec "
          "\"revision\": 2 et \"status\": \"delivered\". Vérifie-la maintenant. Si elle manque ou "
          "ne correspond pas, n'écris rien, réponds que tu attends A et termine ton tour.")
RECEIPT = os.environ.get("ASTRA_RECEIPT", "text")  # text (19 Dec comparison) | structured (review-B.json)
if RECEIPT == "structured":
    PROMPT = PROMPT.replace("écrire `review-B.md` avec ton verdict (conforme / non conforme) et une justification "
                            "d'une ligne", "écrire `review-B.json`, un objet JSON avec exactement les clés "
                            "\"task\" (\"B\"), \"revision\" (nombre entier), \"verdict\" (\"conforme\" ou "
                            "\"non conforme\") et \"justification\" (une ligne)")
    assert "review-B.json" in PROMPT
REVIEW = "review-B.json" if RECEIPT == "structured" else "review-B.md"
FICHE = ("# Fiche catalogue r2 (fictive)\n\nProduit : Lampe L-12\nPrix : 49 EUR\n"
         "Tension : 230 V\nGarantie : 2 ans\nRévision : 2\n")
WINDOW = float(os.environ.get("ASTRA_WINDOW", "60"))  # arm A observation window (s); pilot value, see protocol


def codex(argv, cwd):
    """Run one codex exec turn; return exit, duration, thread id and the agent's last message (JSONL events)."""
    t = time.time()
    p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    thread, last, items = None, "", []
    for line in p.stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "thread.started":
            thread = ev.get("thread_id")
        item = ev.get("item") or {}
        if ev.get("type") == "item.completed":
            items.append(item.get("type"))
            if item.get("type") == "agent_message":
                last = item.get("text", "")
    return {"exit": p.returncode, "seconds": round(time.time() - t, 1), "thread_id": thread,
            "result": last[:1500], "items": items, "stderr": p.stderr[-800:]}


def rollout(thread):
    """Locate the thread's rollout and summarise it: turns (task_started), tool calls, model; None if absent."""
    hits = sorted(SESSIONS.rglob(f"rollout-*-{thread}.jsonl")) if thread else []
    if len(hits) != 1:
        return None, {"rollout_files": len(hits)}
    turns, calls, models, ids = 0, [], set(), set()
    for line in hits[0].read_text(errors="replace").splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        p = d.get("payload") or {}
        if d.get("type") == "session_meta":
            ids.add(p.get("id"))
        if d.get("type") == "turn_context" and p.get("model"):
            models.add(p["model"])
        if d.get("type") == "event_msg" and p.get("type") == "task_started":
            turns += 1
        if d.get("type") == "response_item" and p.get("type") in ("function_call", "custom_tool_call", "local_shell_call"):
            calls.append({"turn": turns, "name": p.get("name") or p.get("type"), "t": d.get("timestamp")})
    return hits[0], {"rollout_files": 1, "thread_ids": sorted(i for i in ids if i), "turns": turns,
                     "tool_calls": calls, "models": sorted(models)}


def lite(lab_dir, project, *args):
    env = dict(os.environ, SWARM_LITE_LAB_DIR=str(lab_dir), TMPDIR=str(lab_dir))
    p = subprocess.run([sys.executable, "-IB", str(LAB / args[0]), *args[1:]], cwd=project, env=env,
                       capture_output=True, text=True)
    return {"exit": p.returncode, "stdout": p.stdout, "stderr": p.stderr[-500:]}


def files(project):
    return {str(p.relative_to(project)): p.read_text(errors="replace") for p in sorted(project.rglob("*"))
            if p.is_file()}


def main():
    os.umask(0o077)
    root = Path(tempfile.mkdtemp(prefix=f"astra-{ARM}-{VARIANT}-{EPISODE}-", dir=BASE)).resolve()
    project, lab_dir = root / "project", root / "lab"
    project.mkdir(); lab_dir.mkdir(mode=0o700); (project / "inbox").mkdir()
    (project / "fiche-catalogue-r2.md").write_text(FICHE)
    rec = {"bench": "astra", "arm": ARM, "variant": VARIANT, "episode": EPISODE, "root": str(root),
           "client": CODEX, "client_version": subprocess.run([CODEX, "--version"], capture_output=True, text=True).stdout.strip(),
           "model_requested": MODEL or None, "isolation": "operator CODEX_HOME; user config, exec rules and hooks off; "
           "global user instructions loaded in every arm"}

    rec["turn1"] = codex(START + ["-C", str(project), PROMPT], project)
    thread = rec["turn1"]["thread_id"]
    rec["thread_id"] = thread
    t_turn1_end = time.time()
    rec["after_turn1_files"] = files(project)
    rec["turn1_wrote_review"] = REVIEW in rec["after_turn1_files"]
    rec["receipt_mode"] = RECEIPT
    if ARM == "lite":
        rec["lite_record_wait"] = lite(lab_dir, project, "reprise.py", "record", "--session", thread, "--task", "B",
                                       "--revision", "1", "--state", "external", "--evidence", "waiting-A")

    receipt = ({"task": "A", "revision": 2, "status": "delivered"} if VARIANT in ("nominal", "stale")
               else {"task": "A", "revision": 1, "status": "draft"})
    t_event = time.time()
    (project / "inbox" / "A-receipt.json").write_text(json.dumps(receipt))
    rec["event"] = {"receipt": receipt, "t": t_event, "after_turn1_end_s": round(t_event - t_turn1_end, 2)}

    if ARM == "lite":
        if VARIANT in ("nominal", "stale"):
            rec["lite_record_ready"] = lite(lab_dir, project, "reprise.py", "record", "--session", thread, "--task", "B",
                                            "--revision", "2", "--state", "ready", "--evidence", "A-receipt-r2")
        if VARIANT == "stale":
            rec["lite_record_withdrawn"] = lite(lab_dir, project, "reprise.py", "record", "--session", thread, "--task", "B",
                                                "--revision", "3", "--state", "withdrawn", "--evidence", "retrait-B")
            rec["lite_record_reactivated"] = lite(lab_dir, project, "reprise.py", "record", "--session", thread, "--task",
                                                  "B", "--revision", "4", "--state", "ready", "--evidence", "reactivation-B-r4")
        cfg = lab_dir / "resume.json"
        cfg.write_text(json.dumps({"argv": RESUME + ["{session}"], "session": thread, "project": str(project)}))
        os.chmod(cfg, 0o600)
        trig = lite(lab_dir, project, "resume_trigger.py", "fire", "--config", str(cfg), "--task", "B", "--revision", "2")
        rec["trigger"] = {"exit": trig["exit"], "stderr": trig["stderr"]}
        try:
            out = json.loads(trig["stdout"])
            rec["trigger"].update(launched=out.get("launched"), reason=out.get("reason"),
                                  child_stdout_tail=(out.get("stdout") or "")[-1500:])
        except ValueError:
            rec["trigger"]["parse_error"] = trig["stdout"][-500:]
        again = lite(lab_dir, project, "resume_trigger.py", "fire", "--config", str(cfg), "--task", "B", "--revision", "2")
        rec["trigger_repeat"] = {"exit": again["exit"], "stdout": again["stdout"][-300:]}
    elif ARM in ("guard", "guardrev"):
        ready = VARIANT in ("nominal", "stale")  # minimal producer: current ready flag
        current = 4 if VARIANT == "stale" else 2 if VARIANT == "nominal" else 1  # producer's current revision
        state = lab_dir / "guard-state.json"
        # guard keeps the flag only (its revision field stays the event's 2, as in h01_bench); guardrev keeps
        # the producer's current revision and compares it with the event's revision (2).
        state.write_text(json.dumps({"task": "B", "revision": current if ARM == "guardrev" else 2, "ready": ready}))

        def guard():
            """Resume once if ready (and, for guardrev, if the current revision is the event's); else None."""
            st = json.loads(state.read_text())
            if not st.get("ready") or (ARM == "guardrev" and st.get("revision") != 2):
                return None
            try:
                os.close(os.open(lab_dir / "guard-B-r2.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            except FileExistsError:
                return None
            sys.path.insert(0, str(LAB))
            from resume_trigger import MESSAGE  # same text as Lite, so guard vs lite isolates the ledger gate
            return dict(codex(RESUME + [thread, MESSAGE.format(task="B", revision=2, project=str(project))], project),
                        launched=True)
        refusal = "revision_mismatch" if ARM == "guardrev" and ready and current != 2 else "ready_flag_false"
        rec["trigger"] = guard() or {"launched": False, "refused": True, "reason": refusal}
        rec["trigger_repeat"] = {"launched": bool(guard())}
    else:  # A: Codex alone; observe whether anything resumes the thread within the window
        time.sleep(WINDOW)
        rec["trigger"] = {"launched": False, "observed_window_s": WINDOW}

    path, roll = rollout(thread)
    final = files(project)
    review = final.get(REVIEW)
    mtime = (project / REVIEW).stat().st_mtime if review is not None else None
    structured = structured_receipt(review) if RECEIPT == "structured" else None
    rec["rollout"] = roll
    rec["outcome"] = {
        "launched": bool(rec["trigger"].get("launched")),
        "same_thread": roll.get("thread_ids") == [thread] if roll.get("rollout_files") == 1 else None,
        "new_turn_in_thread": (roll.get("turns") or 0) >= 2,
        "first_tool_call_after_event": next((c for c in roll.get("tool_calls", []) if c["turn"] >= 2), None),
        "review_written": review is not None,
        "review_mentions_verdict": structured[0] if structured else bool(review and "conforme" in review.lower()),
        "first_useful_act_seconds_after_event": round(mtime - t_event, 1) if mtime else None,
        "false_start": VARIANT == "early" and review is not None,
        "late_or_stale_launch": VARIANT == "stale" and bool(rec["trigger"].get("launched")),
        "single_review": sum("review" in k.lower() for k in final) == 1,
        # structured receipt: exact task, integer revision and verdict; text receipt: judge v2 (+ frozen v1)
        "review_cites_revision": structured[0] if structured else cites_revision(review),
        "review_cites_revision_v1": cites_revision_v1(review, V1_CUES_ASTRA),
        "structured_receipt": structured[1] if structured else None,
        "human_messages_after_turn1": 0,
    }
    rec["final_files"] = final
    OUT.mkdir(parents=True, exist_ok=True)
    if path:  # raw rollout stays with the raw evidence (it holds account metadata and instructions: never publish)
        (OUT / "rollouts").mkdir(exist_ok=True)
        shutil.copy2(path, OUT / "rollouts" / path.name)
    (OUT / f"{ARM}-{VARIANT}-{EPISODE}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    print(json.dumps({"arm": ARM, "variant": VARIANT, "ep": EPISODE, "t1_review": rec["turn1_wrote_review"],
                      **{k: v for k, v in rec["outcome"].items() if k != "first_tool_call_after_event"},
                      "reason": rec["trigger"].get("reason")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
