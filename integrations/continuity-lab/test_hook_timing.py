"""Synthetic timing and isolation tests; never uses the active client or ledger."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import reprise


class HookTiming(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.db = self.root / "isolated.sqlite3"
        self.event = {"hook_event_name": "UserPromptSubmit",
                      "cwd": str(self.root), "session_id": "synthetic"}

    def stop(self, **extra):
        return dict(self.event, hook_event_name="Stop", stop_hook_active=False, **extra)

    def test_submit_with_and_without_native_id_then_competing_stop(self):
        for turn_id in ({}, {"turn_id": "native-synthetic"}):
            self.event["session_id"] = "case-" + str(bool(turn_id))
            timing = []
            result = reprise.hook(self.db, self.event | turn_id, _test_timing=timing)
            self.assertIn("hookSpecificOutput", result)
            self.assertEqual(["schema", "event"], [r["phase"] for r in timing])
            self.assertEqual(["committed", "committed"], [r["status"] for r in timing])
            self.assertTrue(all(r["begin_ns"] >= 0 and r["held_ns"] >= 0 for r in timing))
            if turn_id:
                self.assertEqual(reprise.hook(self.db, self.stop()), {})
            else:
                with sqlite3.connect(self.db) as db:
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM identified_turns").fetchone()[0], 0)
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(lambda _: reprise.hook(self.db, self.stop(**turn_id)), range(8)))
            self.assertEqual(sum(r.get("decision") == "block" for r in results), 1)
            self.assertEqual(results.count({}), 7)

    def test_native_entrypoint_ignores_external_opt_in(self):
        env = dict(os.environ, SWARM_LITE_LAB_DIR=str(self.root), TMPDIR=str(self.root), SWARM_HOOK_TIMING="1")
        entry = [sys.executable, "-I", str(Path(reprise.__file__)), "hook"]
        for event, expected_key in ((self.event, "hookSpecificOutput"), (self.stop(), "decision")):
            proc = subprocess.run(entry, input=json.dumps(event | {"_test_timing": True}), text=True,
                                  env=env, capture_output=True, check=True)
            self.assertEqual(proc.stderr, "")
            self.assertIn(expected_key, json.loads(proc.stdout))
            self.assertNotIn("held_ns", proc.stdout)

    def test_begin_failure_and_rollback_are_distinguished(self):
        owner = sqlite3.connect(self.db)
        peer = sqlite3.connect(self.db, timeout=0)
        self.addCleanup(owner.close)
        self.addCleanup(peer.close)
        with owner:
            owner.execute("CREATE TABLE example (value TEXT)")
            owner.execute("BEGIN IMMEDIATE")
            timing = []
            with self.assertRaises(sqlite3.OperationalError):
                with reprise._immediate(peer, timing=timing, phase="event"):
                    self.fail("BEGIN should have failed")
            self.assertEqual(timing[0]["status"], "begin_failed")
            self.assertIsNone(timing[0]["held_ns"])
        with self.assertRaises(ValueError):
            with reprise._immediate(peer, timing=timing, phase="event"):
                peer.execute("INSERT INTO example VALUES ('synthetic')")
                raise ValueError("synthetic rollback")
        self.assertEqual(timing[1]["status"], "rolled_back_or_commit_failed")
        self.assertEqual(owner.execute("SELECT * FROM example").fetchall(), [])
