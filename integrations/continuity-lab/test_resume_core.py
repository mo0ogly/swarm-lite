"""resume_core: same decisions as the full trigger on every recorded state, with one file and no database."""
import json
import os
from pathlib import Path
import tempfile
import unittest

import resume_core as core
import resume_trigger as full
from reprise import connect, record


class Client:
    """Fake client: counts launches, returns a code, raises, or runs a callback during the turn."""
    def __init__(self, code=0, error=None, during=None):
        self.calls, self.code, self.error, self.during = [], code, error, during

    def __call__(self, argv, **kw):
        self.calls.append(argv)
        if self.error:
            raise self.error
        if self.during:
            self.during()
        return type("Done", (), {"returncode": self.code, "stdout": "{}"})()


class ResumeCore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=os.environ.get("SWARM_LITE_LAB_DIR") or os.environ["TMPDIR"])
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        for d in ("project", "claims"):
            (self.root / d).mkdir()
        self.config = self.root / "core.json"
        self.config.write_text(json.dumps({"argv": ["agent", "--resume", "{session}"], "session": "s1",
                                           "project": str(self.root / "project"), "state": str(self.root / "state.json"),
                                           "claims": str(self.root / "claims")}))

    def state(self, rev, state, task="B"):
        (self.root / "state.json").write_text(json.dumps({task: {"revision": rev, "state": state}}))

    def fire(self, client, rev=2, busy=()):
        return core.fire(self.config, "B", rev, run=client, busy=lambda s: list(busy))

    def test_same_message_as_the_full_trigger(self):
        self.assertEqual(core.MESSAGE, full.MESSAGE)

    def test_same_decision_as_the_full_trigger_on_every_state(self):
        """Five states x same, newer or older revision x already claimed or not x active turn or not."""
        n = 0
        for state in ("ready", "human", "external", "withdrawn", "delivered"):
            for rev in (1, 2, 3):
                for claimed in (False, True):
                    for busy in ((), (42,)):
                        with self.subTest(state=state, rev=rev, claimed=claimed, busy=busy):
                            self.doCleanups(); self.setUp()
                            ledger = self.root / "ledger.sqlite3"
                            cfg = self.root / "resume.json"
                            cfg.write_text(json.dumps({"argv": ["agent"], "session": "s1", "project": str(self.root / "project")}))
                            db = connect(ledger)
                            self.addCleanup(db.close)
                            if claimed:  # the same revision 2 was launched once before
                                record(db, str(self.root / "project"), "s1", "B", 2, "ready", "e")
                                self.state(2, "ready")
                                full.fire(cfg, "B", 2, ledger=ledger, run=Client(), active=lambda s: [])
                                self.fire(Client())
                                db.execute("DELETE FROM tasks"); db.commit()
                            record(db, str(self.root / "project"), "s1", "B", rev, state, "e")
                            self.state(rev, state)
                            a, b = Client(), Client()
                            x = full.fire(cfg, "B", 2, ledger=ledger, run=a, active=lambda s: list(busy))[0]
                            y = self.fire(b, busy=busy)[0]
                            self.assertEqual((x, len(a.calls)), (y, len(b.calls)))
                            self.assertEqual(len(b.calls), int(state == "ready" and rev == 2 and not claimed and not busy))
                            n += 1
        self.assertEqual(n, 60)

    def test_failure_is_reported_listed_and_never_replayed(self):
        self.state(2, "ready")
        self.assertEqual(self.fire(Client(code=1))[0], 9)
        later = Client()
        self.assertEqual(self.fire(later)[0], 4)
        self.assertEqual(later.calls, [])
        self.assertEqual(core.claims(core.read_config(self.config)), [{"claim": "B@2.json", "outcome": "client_failed"}])

    def test_client_that_never_started_leaves_no_claim(self):
        self.state(2, "ready")
        self.assertEqual(self.fire(Client(error=FileNotFoundError("agent")))[0], 5)
        self.assertEqual(self.fire(Client())[0], 0)
        self.assertEqual(core.claims(core.read_config(self.config)), [])

    def test_interrupted_launch_is_listed(self):
        self.state(2, "ready")
        with self.assertRaises(KeyboardInterrupt):
            self.fire(Client(error=KeyboardInterrupt()))
        self.assertEqual(core.claims(core.read_config(self.config)), [{"claim": "B@2.json", "outcome": "claimed"}])

    def test_task_changed_during_the_turn(self):
        for later, code in (((3, "withdrawn"), 10), ((3, "ready"), 10), ((3, "delivered"), 0)):
            with self.subTest(later=later):
                self.doCleanups(); self.setUp()
                self.state(2, "ready")
                self.assertEqual(self.fire(Client(during=lambda: self.state(*later)))[0], code)

    def test_unreadable_state_or_unsafe_task_launches_nothing(self):
        client = Client()
        for text in ("", "[]", '{"B": {"revision": "2", "state": "ready"}}'):
            (self.root / "state.json").write_text(text)
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.fire(client)
        self.state(2, "ready")
        for task in ("../B", "", "B/1"):
            with self.subTest(task=task), self.assertRaises(ValueError):
                core.fire(self.config, task, 2, run=client, busy=lambda s: [])
        self.assertEqual(client.calls, [])


if __name__ == "__main__":
    unittest.main()
