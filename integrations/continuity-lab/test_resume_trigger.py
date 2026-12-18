"""H01 regressions for the resume trigger: no early start, one launch, no uncertain replay."""
import json
import os
from pathlib import Path
import tempfile
import unittest

from reprise import connect, record
from resume_trigger import MESSAGE, fire


class FakeRun:
    """Count launches without starting any client."""
    def __init__(self, error=None):
        self.calls, self.error = [], error

    def __call__(self, argv, **kw):
        self.calls.append((argv, kw["cwd"]))
        if self.error:
            raise self.error
        return type("Done", (), {"returncode": 0, "stdout": "{}"})()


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
        self.assertEqual(argv[-1], MESSAGE.format(task="B", revision=2))
        self.assertEqual(cwd, str(self.project))
        code, result = self.fire(run)                      # repeated event
        self.assertEqual((code, result["reason"]), (4, "already_claimed:exited"))
        self.assertEqual(len(run.calls), 1)

    def test_failed_launch_is_not_replayed(self):
        self.state(2, "ready")
        failing = FakeRun(error=FileNotFoundError("agent"))
        self.assertEqual(self.fire(failing)[0], 5)
        later = FakeRun()
        self.assertEqual(self.fire(later), (4, {"launched": False, "reason": "already_claimed:launch_failed"}))
        self.assertEqual(later.calls, [])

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

    def test_message_grants_nothing(self):
        text = MESSAGE.format(task="B", revision=2)
        self.assertIn("n’accorde aucune autorisation", text)


if __name__ == "__main__":
    unittest.main()
