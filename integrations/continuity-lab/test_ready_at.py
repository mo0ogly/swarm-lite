"""ready-at: the revision rule that carried Lite's effect on stale events (H01 Astra D2), read-only."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from reprise import connect, ready_at, record

HERE = Path(__file__).resolve().parent


class ReadyAt(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=os.environ["SWARM_LITE_LAB_DIR"])
        self.project = str(Path(self.tmp.name).resolve())
        self.db = connect(Path(self.tmp.name) / "ledger.sqlite3")

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_rules(self):
        self.assertEqual(ready_at(self.db, self.project, "s", "B", 2), (False, "unknown"))
        record(self.db, self.project, "s", "B", 2, "ready", "recu-A-r2")
        self.assertEqual(ready_at(self.db, self.project, "s", "B", 2), (True, "ready"))
        self.assertEqual(ready_at(self.db, self.project, "s", "B", 1), (False, "stale_revision:current=2:ready"))
        self.assertEqual(ready_at(self.db, self.project, "other", "B", 2), (False, "unknown"))  # session scope
        record(self.db, self.project, "s", "B", 3, "withdrawn", "retrait")
        self.assertEqual(ready_at(self.db, self.project, "s", "B", 3), (False, "not_ready:withdrawn"))
        record(self.db, self.project, "s", "B", 4, "ready", "reactivation")
        self.assertEqual(ready_at(self.db, self.project, "s", "B", 2), (False, "stale_revision:current=4:ready"))

    def test_cli_exit_codes_and_read_only(self):
        lab = Path(self.tmp.name) / "lab"
        lab.mkdir(mode=0o700)
        env = dict(os.environ, SWARM_LITE_LAB_DIR=str(lab), TMPDIR=str(lab))

        def run(*args):
            return subprocess.run([sys.executable, "-IB", str(HERE / "reprise.py"), *args], cwd=self.project,
                                  env=env, capture_output=True, text=True)
        p = run("ready-at", "--session", "s", "--task", "B", "--revision", "2")
        self.assertEqual(p.returncode, 1, p.stderr)  # no ledger yet: unreadable, never "ready"
        self.assertIn("not ready", p.stderr)
        self.assertEqual(run("record", "--session", "s", "--task", "B", "--revision", "2", "--state", "ready",
                             "--evidence", "recu").returncode, 0)
        p = run("ready-at", "--session", "s", "--task", "B", "--revision", "2")
        self.assertEqual((p.returncode, json.loads(p.stdout)), (0, {"ready": True, "reason": "ready"}))
        p = run("ready-at", "--session", "s", "--task", "B", "--revision", "1")
        self.assertEqual(p.returncode, 3)
        self.assertEqual(json.loads(p.stdout)["reason"], "stale_revision:current=2:ready")


if __name__ == "__main__":
    unittest.main()
