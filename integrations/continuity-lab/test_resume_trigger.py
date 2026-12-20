"""H01 regressions for the resume trigger: no early start, one launch, no uncertain replay."""
import json
import os
from pathlib import Path
import tempfile
import time
import unittest

from reprise import connect, record
from postcheck import digest
from resume_trigger import MESSAGE, available_mb, fire, resolve, tick, unresolved


class FakeRun:
    """Count launches without starting any client."""
    def __init__(self, error=None, code=0):
        self.calls, self.error, self.code = [], error, code

    def __call__(self, argv, **kw):
        self.calls.append((argv, kw["cwd"]))
        if self.error:
            raise self.error
        return type("Done", (), {"returncode": self.code, "stdout": "{}"})()


class ResumeTrigger(unittest.TestCase):
    def setUp(self):
        base = Path(os.environ.get("SWARM_LITE_LAB_DIR") or os.environ["TMPDIR"])
        self.tmp = tempfile.TemporaryDirectory(dir=base)
        root = Path(self.tmp.name).resolve()
        self.project = root / "project"
        self.project.mkdir()
        self.ledger = root / "ledger.sqlite3"
        self.config = root / "resume.json"
        self.config.write_text(json.dumps({"argv": ["agent", "--resume", "{session}"],
                                           "session": "B-session", "project": str(self.project)}))
        self.db = connect(self.ledger)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def state(self, rev, state):
        record(self.db, str(self.project), "B-session", "B", rev, state, f"receipt-A-r{rev}")

    def fire(self, run, rev=2):
        return fire(self.config, "B", rev, ledger=self.ledger, run=run)

    def test_not_ready_never_launches(self):
        """Counter-proof: no receipt, human wait, wrong revision or superseded marker."""
        run = FakeRun()
        self.assertEqual(self.fire(run)[0], 3)            # no task at all
        self.state(1, "human")
        self.assertEqual(self.fire(run, 1)[0], 3)         # legitimate human wait
        self.state(2, "ready")
        self.assertEqual(self.fire(run, 1)[0], 3)         # stale revision
        self.assertEqual(self.fire(run, 3)[0], 3)         # future revision
        self.state(3, "withdrawn")
        self.assertEqual(self.fire(run, 2)[0], 3)         # superseded before the event
        self.assertEqual(run.calls, [])

    def test_ready_launches_same_session_once(self):
        self.state(2, "ready")
        run = FakeRun()
        code, result = self.fire(run)
        self.assertEqual((code, result["launched"]), (0, True))
        argv, cwd = run.calls[0]
        self.assertEqual(argv[:3], ["agent", "--resume", "B-session"])
        self.assertEqual(argv[-1], MESSAGE.format(task="B", revision=2, project=str(self.project)))
        self.assertIn(str(self.project), argv[-1])  # absolute project folder given to the agent
        self.assertEqual(cwd, str(self.project))
        code, result = self.fire(run)                      # repeated event
        self.assertEqual((code, result["reason"]), (4, "already_claimed:exited"))
        self.assertEqual(len(run.calls), 1)

    def test_client_that_never_started_may_be_launched_by_a_later_event(self):
        """20 Dec 2026: no process ran, so no effect is possible; the claim must not lose the task."""
        self.state(2, "ready")
        failing = FakeRun(error=FileNotFoundError("agent"))
        self.assertEqual(self.fire(failing)[0], 5)
        later = FakeRun()
        self.assertEqual(self.fire(later)[0], 0)
        self.assertEqual(len(later.calls), 1)
        self.assertEqual(self.fire(later)[0], 4)  # launched once: closed again

    def test_other_launch_error_is_kept_for_a_human(self):
        """An error that may follow a start (here a broken pipe) proves nothing: never replayed, always listed."""
        self.state(2, "ready")
        self.assertEqual(self.fire(FakeRun(error=BrokenPipeError("agent")))[0], 5)
        later = FakeRun()
        self.assertEqual(self.fire(later), (4, {"launched": False, "reason": "already_claimed:launch_failed"}))
        self.assertEqual(later.calls, [])
        self.assertEqual([c["status"] for c in unresolved(self.db, (str(self.project), "B-session"))], ["launch_failed"])

    def test_failed_client_is_reported_and_never_replayed(self):
        """20 Dec 2026 probe: a client that exited 1 (model service down) was reported as a success, code 0."""
        self.state(2, "ready")
        code, result = self.fire(FakeRun(code=1))
        self.assertEqual((code, result["launched"], result["reason"]), (9, True, "client_failed"))
        later = FakeRun()
        self.assertEqual(self.fire(later)[0], 4)
        self.assertEqual(later.calls, [])

    def test_task_changed_during_the_turn_is_reported(self):
        for later, expected in (((3, "withdrawn"), 10), ((3, "ready"), 10), ((3, "delivered"), 0)):
            with self.subTest(later=later):
                self.tearDown(); self.setUp()
                self.state(2, "ready")

                def run(argv, **kw):
                    self.state(*later)
                    return type("Done", (), {"returncode": 0, "stdout": "{}"})()
                self.assertEqual(self.fire(run)[0], expected)

    def resolve(self, outcome, rev=2, **kw):
        return resolve(self.config, "B", rev, outcome, "preuve-1", ledger=self.ledger, active=kw.get("active", lambda s: []))

    def test_proof_of_no_effect_reopens_exactly_one_launch(self):
        self.state(2, "ready")
        self.fire(FakeRun(code=1))
        self.assertEqual(self.resolve("no_effect"), (0, {"resolved": "no_effect", "reopened": True}))
        run = FakeRun()
        self.assertEqual(self.fire(run)[0], 0)
        self.assertEqual(self.fire(run)[0], 4)
        self.assertEqual(len(run.calls), 1)
        self.assertEqual(self.db.execute("SELECT outcome,evidence,from_status FROM resume_resolutions").fetchall(),
                         [("no_effect", "preuve-1", "client_failed")])

    def test_proof_of_effect_closes_without_launch(self):
        self.state(2, "ready")
        self.fire(FakeRun(code=1))
        self.assertEqual(self.resolve("effect"), (0, {"resolved": "effect", "reopened": False}))
        self.assertEqual(unresolved(self.db, (str(self.project), "B-session")), [])
        self.assertEqual(self.fire(FakeRun())[0], 4)

    def test_resolution_refused_without_doubt_or_during_a_turn(self):
        self.state(2, "ready")
        self.assertEqual(self.resolve("no_effect")[0], 4)            # nothing claimed
        self.fire(FakeRun())
        self.assertEqual(self.resolve("no_effect")[0], 4)            # client ended normally: not in doubt
        self.tearDown(); self.setUp()
        self.state(2, "ready")
        self.fire(FakeRun(code=1))
        self.assertEqual(self.resolve("no_effect", active=lambda s: [42])[0], 7)
        with self.assertRaises(ValueError):
            self.resolve("maybe")
        with self.assertRaises(ValueError):
            resolve(self.config, "B", 2, "no_effect", " ", ledger=self.ledger, active=lambda s: [])
        self.assertEqual(self.fire(FakeRun())[0], 4)                 # refusals reopened nothing

    def test_no_effect_on_a_superseded_revision_does_not_reopen(self):
        self.state(2, "ready")
        self.fire(FakeRun(code=1))
        self.state(3, "withdrawn")
        self.assertEqual(self.resolve("no_effect"), (0, {"resolved": "no_effect", "reopened": False}))
        self.assertEqual(self.fire(FakeRun())[0], 3)

    def test_new_revision_gets_its_own_launch(self):
        self.state(2, "ready")
        run = FakeRun()
        self.fire(run)
        self.state(3, "ready")
        self.assertEqual(self.fire(run, 3)[0], 0)
        self.assertEqual(len(run.calls), 2)

    def test_invalid_config_refused_before_any_claim(self):
        self.state(2, "ready")
        for bad in ({}, {"argv": [], "session": "B-session", "project": str(self.project)},
                    {"argv": ["a"], "session": "B-session", "project": "relative"},
                    {"argv": ["a"], "session": "B-session", "project": str(self.project), "extra": 1}):
            with self.subTest(bad=bad):
                self.config.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    self.fire(FakeRun())
        claims = self.db.execute("SELECT name FROM sqlite_master WHERE name='resume_claims'").fetchone()
        self.assertIsNone(claims)

    def test_texts_neither_grant_nor_withdraw_what_the_instruction_allows(self):
        """19 Dec 2026: "n’accorde aucune autorisation" made resumed agents wait for an approval they already had."""
        from stop_gap import ACTION, CONTEXT
        text = MESSAGE.format(task="B", revision=2, project="/p")
        for t in (text, ACTION, CONTEXT):
            with self.subTest(text=t[:40]):
                self.assertNotIn("aucune autorisation", t.lower())
                self.assertIn("n’ajoute aucun droit", t)
                self.assertIn("n’en retire aucun", t)
        self.assertIn("si elle pose une autre condition, vérifie-la d’abord", text)
        self.assertIn("relis maintenant", text)




class ActiveTurn(unittest.TestCase):
    """A thread whose client is still running is not resumed; no claim is taken."""
    setUp, tearDown, state = ResumeTrigger.setUp, ResumeTrigger.tearDown, ResumeTrigger.state

    def test_live_process_with_session_blocks_then_later_event_launches(self):
        import subprocess, sys
        from resume_trigger import active_session
        self.state(2, "ready")
        live = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)", "--resume", "B-session"])
        try:
            self.assertIn(live.pid, active_session("B-session"))
            run = FakeRun()
            code, result = fire(self.config, "B", 2, ledger=self.ledger, run=run)
            self.assertEqual((code, result["reason"]), (7, "active_turn"))
            self.assertEqual(run.calls, [])
            self.assertIsNone(self.db.execute("SELECT 1 FROM sqlite_master WHERE name='resume_claims'").fetchone())
        finally:
            live.kill(); live.wait()
        self.assertNotIn(live.pid, active_session("B-session"))
        run = FakeRun()
        self.assertEqual(fire(self.config, "B", 2, ledger=self.ledger, run=run)[0], 0)
        self.assertEqual(len(run.calls), 1)

    def test_other_session_does_not_block(self):
        import subprocess, sys
        from resume_trigger import active_session
        live = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)", "--resume", "other-session"])
        try:
            self.assertEqual(active_session("B-session"), [])
        finally:
            live.kill(); live.wait()

class Writer:
    """Fake client that writes review-B.md only on the listed call numbers."""
    def __init__(self, project, write_on):
        self.project, self.write_on, self.calls = project, set(write_on), []

    def __call__(self, argv, **kw):
        self.calls.append(argv[-1])
        if len(self.calls) in self.write_on:
            (self.project / "review-B.md").write_text("Verdict : conforme\n")
        return type("Done", (), {"returncode": 0, "stdout": "{}"})()


class ResumeWithPostcheck(unittest.TestCase):
    """Close the loop: resume, check postconditions on files, correct at most once."""
    tearDown, state, fire = ResumeTrigger.tearDown, ResumeTrigger.state, ResumeTrigger.fire

    def setUp(self):
        ResumeTrigger.setUp(self)
        spec = {"version": 1, "files": [{"id": "review", "name": "review-B.md", "folder": str(self.project) + "/"}]}
        cfg = json.loads(self.config.read_text())
        cfg["postcheck"] = {"spec": spec, "spec_sha256": digest(spec)}
        self.config.write_text(json.dumps(cfg))
        self.state(2, "ready")

    def test_effect_on_first_resume_is_verified(self):
        run = Writer(self.project, {1})
        code, result = self.fire(run)
        self.assertEqual((code, result["postcheck"], len(run.calls)), (0, ["complete"], 1))

    def test_false_completion_gets_one_correction(self):
        run = Writer(self.project, {2})
        code, result = self.fire(run)
        self.assertEqual((code, result["postcheck"]), (0, ["incomplete", "complete"]))
        self.assertIn("Create " + str(self.project) + "/review-B.md.", run.calls[1])
        self.assertIn("grants no new permission", run.calls[1])

    def test_never_more_than_one_correction(self):
        run = Writer(self.project, set())
        code, result = self.fire(run)
        self.assertEqual((code, result["postcheck"], len(run.calls)), (6, ["incomplete", "incomplete"], 2))
        self.assertEqual(self.fire(run)[0], 4)
        self.assertEqual(len(run.calls), 2)

    def test_no_correction_after_withdrawal_or_new_revision(self):
        """Jarvis review 19 Dec 2026: the correction must not outlive the decision that allowed the first launch."""
        for later in ((3, "withdrawn"), (3, "ready")):  # the ledger records a withdrawal as a new revision
            with self.subTest(later=later):
                self.tearDown(); self.setUp()

                calls = []

                def run(argv, **kw):
                    calls.append(argv)
                    if len(calls) == 1:
                        self.state(*later)
                    return type("Done", (), {"returncode": 0, "stdout": "{}"})()
                code, result = self.fire(run)
                self.assertEqual(code, 3)
                self.assertEqual(result["postcheck"], ["incomplete"])
                self.assertTrue(result["reason"].startswith("correction_refused:"), result["reason"])
                self.assertEqual(len(calls), 1)  # one launch only

    def test_correction_still_possible_when_the_resumed_prompt_consumed_the_reminder(self):
        """20 Dec 2026: Lite's own UserPromptSubmit hook marks the task as shown; that is not a withdrawal."""
        from reprise import hook
        calls = []

        def run(argv, **kw):
            calls.append(argv)
            hook(self.ledger, {"hook_event_name": "UserPromptSubmit", "session_id": "B-session", "cwd": str(self.project),
                               "prompt": argv[-1]})
            if len(calls) == 2:
                (self.project / "review-B.md").write_text("Verdict : conforme\n")
            return type("Done", (), {"returncode": 0, "stdout": "{}"})()
        code, result = self.fire(run)
        self.assertEqual((code, result["postcheck"]), (0, ["incomplete", "complete"]))

    def test_no_correction_while_a_turn_is_active(self):
        run = Writer(self.project, set())
        seen = []

        def active(session):
            seen.append(session)
            return [4242] if len(seen) == 2 else []  # free at the claim, busy before the correction
        code, result = fire(self.config, "B", 2, ledger=self.ledger, run=run, active=active)
        self.assertEqual((code, len(run.calls), result["reason"]), (7, 1, "correction_refused:active_turn"))

    def test_ledger_counts_launches(self):
        self.fire(Writer(self.project, set()))
        row = self.db.execute("SELECT status, launches FROM resume_claims WHERE task='B' AND rev=2").fetchone()
        self.assertEqual(row, ("unmet_after_correction", 2))

    def test_invalid_postcheck_entry_refused(self):
        cfg = json.loads(self.config.read_text())
        cfg["postcheck"] = {"spec": {}}
        self.config.write_text(json.dumps(cfg))
        with self.assertRaises(ValueError):
            self.fire(Writer(self.project, {1}))


class Tick(unittest.TestCase):
    """Periodic pass: finds the ready task itself, launches at most once, refuses when unsure."""
    tearDown, state = ResumeTrigger.tearDown, ResumeTrigger.state

    def setUp(self):
        ResumeTrigger.setUp(self)
        self.transcript = self.config.with_name("transcript.jsonl")
        self.transcript.write_text("{}")
        self.age(600)
        cfg = json.loads(self.config.read_text())
        cfg["tick"] = {"transcript": str(self.transcript), "quiet_seconds": 300, "min_available_mb": 1024}
        self.config.write_text(json.dumps(cfg))
        self.run_ = FakeRun()

    def age(self, seconds):
        then = time.time() - seconds
        os.utime(self.transcript, (then, then))

    def tick(self, **kw):
        kw = {"ledger": self.ledger, "run": self.run_, "active": lambda s: [], "memory": lambda: 4096, **kw}
        return tick(self.config, **kw)

    def test_ready_task_resumes_same_session_once(self):
        self.state(2, "ready")
        code, result = self.tick()
        self.assertEqual((code, result["task"], result["revision"], result["launched"]), (0, "B", 2, True))
        self.assertEqual(self.run_.calls[0][0][:3], ["agent", "--resume", "B-session"])
        code, result = self.tick()  # next pass, same state
        self.assertEqual((code, result["reason"], len(self.run_.calls)), (3, "nothing_ready", 1))

    def test_unresolved_launch_is_repeated_at_every_pass_never_replayed(self):
        """20 Dec 2026: the second pass used to answer "nothing_ready" and the task was lost."""
        self.state(2, "ready")
        self.run_ = FakeRun(code=1)
        self.assertEqual(self.tick()[0], 9)
        for _ in range(2):
            code, result = self.tick()
            self.assertEqual((code, result["reason"]), (9, "unresolved_claims"))
            self.assertEqual([(c["task"], c["revision"], c["status"]) for c in result["unresolved"]], [("B", 2, "client_failed")])
        self.assertEqual(len(self.run_.calls), 1)

    def test_interrupted_pass_is_listed(self):
        """The trigger died during the turn: the claim has no outcome and must be visible."""
        self.state(2, "ready")

        def run(argv, **kw):
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.tick(run=run)
        code, result = self.tick()
        self.assertEqual((code, result["unresolved"][0]["status"]), (9, "claimed"))

    def test_client_that_never_started_is_retried_by_later_passes(self):
        self.state(2, "ready")
        self.assertEqual(self.tick(run=FakeRun(error=FileNotFoundError("agent")))[0], 5)
        self.assertEqual(self.tick()[0], 0)
        self.assertEqual(self.tick()[0], 3)
        self.assertEqual(len(self.run_.calls), 1)

    def test_claimed_task_does_not_hide_the_next_one(self):
        self.state(2, "ready")
        self.tick()
        record(self.db, str(self.project), "B-session", "C", 1, "ready", "receipt-C")
        self.assertEqual(self.tick()[1]["task"], "C")

    def test_no_launch_while_waiting_active_recent_or_low_memory(self):
        self.assertEqual(self.tick()[1]["reason"], "nothing_ready")
        self.state(1, "human")
        self.assertEqual(self.tick()[0], 3)
        self.state(2, "ready")
        self.assertEqual(self.tick(active=lambda s: [42])[:1], (7,))
        code, result = self.tick(memory=lambda: 1023)
        self.assertEqual((code, result["reason"]), (8, "low_memory"))
        self.age(10)
        code, result = self.tick()
        self.assertEqual((code, result["reason"]), (7, "recent_activity"))
        self.assertEqual(self.run_.calls, [])
        self.age(600)
        self.assertEqual(self.tick()[0], 0)  # refusals above claimed nothing

    def test_overlapping_pass_is_refused(self):
        self.state(2, "ready")
        inner = []

        def run(argv, **kw):
            inner.append(self.tick())
            return type("Done", (), {"returncode": 0, "stdout": "{}"})()
        self.assertEqual(self.tick(run=run)[0], 0)
        self.assertEqual(inner, [(8, {"launched": False, "reason": "pass_running"})])
        self.assertEqual(self.run_.calls, [])

    def test_unobservable_session_or_missing_limits_refused(self):
        self.state(2, "ready")
        self.transcript.unlink()
        with self.assertRaises(OSError):
            self.tick()
        good = json.loads(self.config.read_text())
        for bad in (None, {}, {**good["tick"], "quiet_seconds": 0}, {**good["tick"], "min_available_mb": True}):
            with self.subTest(bad=bad):
                cfg = {k: v for k, v in good.items() if k != "tick"}
                self.config.write_text(json.dumps(cfg if bad is None else {**cfg, "tick": bad}))
                with self.assertRaises(ValueError):
                    self.tick()
        self.assertEqual(self.run_.calls, [])

    def test_memory_reading(self):
        self.assertGreater(available_mb(), 0)


if __name__ == "__main__":
    unittest.main()
