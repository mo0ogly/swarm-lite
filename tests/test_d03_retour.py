"""Portable, synthetic D03-retour-R1 checks. No campaign or provider is started."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from threading import Barrier
import unittest

from campaigns.cases import d03_retour as fixture


ROOT = Path(__file__).resolve().parents[1]


class D03Retour(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.path = self.root / "destination.sqlite"

    def cli(self, module, *args, expected=0):
        proc = subprocess.run([sys.executable, "-B", "-m", module, *args], cwd=ROOT,
                              capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, expected, proc.stderr)
        if expected == 0:
            return json.loads(proc.stdout)
        self.assertFalse(proc.stdout)
        return proc.stderr.strip()

    def test_fixture_entry_point_and_receiver(self):
        result = self.cli("campaigns.cases.d03_retour")
        self.assertEqual(result["inputs"], [
            ["order", 1, 12], ["order", 2, 9], ["order", 3, 12], ["stock", 1, 5]])
        self.assertEqual(result["products"], [
            ["D2", "order", 2, 9], ["D3", "order", 3, 12], ["I1", "stock", 1, 5]])
        self.assertEqual(result["held"], ["held_stale", None])
        self.assertEqual(result["independent"], ["received", 1])
        self.assertEqual(result["fresh"], ["received", 2])
        self.assertEqual(result["retry"], ["already_received", 2])
        self.assertEqual(result["receipts"], [
            [1, "I1", "I", 1, 5], [2, "D3", "D", 3, 12]])

    def test_equal_payload_does_not_make_an_old_generation_current(self):
        with closing(sqlite3.connect(self.path)) as db:
            fixture.initialize(db)
            fixture.revise(db, "order", 12)
            fixture.prepare(db, "A1", "D")
            fixture.revise(db, "order", 9)
            fixture.revise(db, "order", 12)
            self.assertEqual(fixture.deliver(db, "A1"), ("held_stale", None))
        self.assertEqual(fixture.observe(self.path), [])

    def test_content_only_receiver_accepts_old_product_after_restore(self):
        with closing(sqlite3.connect(self.path)) as db:
            fixture.initialize(db)
            fixture.revise(db, "order", 12)
            fixture.prepare(db, "A1", "D")
            fixture.revise(db, "order", 9)
            fixture.prepare(db, "D2", "D")
            fixture.revise(db, "order", 12)
            fixture.prepare(db, "D3", "D")

            # The comparison receiver admits products by the current units alone.
            db.execute("""
                CREATE TEMP TABLE content_only_receipts AS
                SELECT p.id FROM products AS p
                WHERE p.units = (
                    SELECT i.units FROM inputs AS i WHERE i.source = p.source
                    ORDER BY i.generation DESC LIMIT 1
                )
            """)
            received = db.execute("SELECT id FROM content_only_receipts ORDER BY id").fetchall()
            self.assertEqual(received, [("A1",), ("D3",)])

            self.assertEqual(fixture.deliver(db, "A1"), ("held_stale", None))
            self.assertEqual(fixture.deliver(db, "D2"), ("held_stale", None))
            self.assertEqual(fixture.deliver(db, "D3"), ("received", 1))
        self.assertEqual(fixture.observe(self.path), [(1, "D3", "D", 3, 12)])

    def test_retry_of_a_previously_received_product_after_restore(self):
        with closing(sqlite3.connect(self.path)) as db:
            fixture.initialize(db)
            fixture.revise(db, "order", 12)
            fixture.revise(db, "order", 9)
            fixture.prepare(db, "D2", "D")
            self.assertEqual(fixture.deliver(db, "D2"), ("received", 1))
            fixture.revise(db, "order", 12)
        with closing(sqlite3.connect(self.path)) as reopened:
            self.assertEqual(fixture.deliver(reopened, "D2"), ("already_received", 1))
        self.assertEqual(fixture.observe(self.path), [(1, "D2", "D", 2, 9)])

    def test_two_callers_one_destination_effect(self):
        with closing(sqlite3.connect(self.path)) as db:
            fixture.initialize(db)
            fixture.revise(db, "order", 12)
            fixture.prepare(db, "one", "D")
            fixture.prepare(db, "other", "D")
        start = Barrier(2)

        def submit():
            with closing(sqlite3.connect(self.path)) as db:
                start.wait(timeout=5)
                return fixture.deliver(db, "one")

        with ThreadPoolExecutor(max_workers=2) as pool:
            calls = [pool.submit(submit) for _ in range(2)]
            results = [call.result(timeout=15) for call in calls]
        self.assertCountEqual(results, [("received", 1), ("already_received", 1)])
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(fixture.deliver(db, "other"), ("slot_occupied", None))
        self.assertEqual(fixture.observe(self.path), [(1, "one", "D", 1, 12)])

    def test_receiver_receipt_handoff_via_manual_controller_cli(self):
        fixture.scenario(self.path)
        receipts = {row[1]: row for row in fixture.observe(self.path)}
        self.assertNotIn("D2", receipts)
        ledger = self.root / "controller.sqlite"
        plan = self.root / "plan.json"
        plan.write_text(json.dumps({"schema": 1, "tasks": [
            {"id": "D", "revision": 3, "objective": "Prepare current order",
             "expected_delivery": "Destination receipt", "depends_on": []},
            {"id": "I", "revision": 1, "objective": "Count independent stock",
             "expected_delivery": "Destination receipt", "depends_on": []}]}),
            encoding="utf-8")

        def controller(*args, expected=0):
            return self.cli("swarm_lite.controller", "--db", str(ledger), *args,
                            expected=expected)

        controller("init", str(plan))
        for product in ("I1", "D3"):
            seq, _, task, generation, _ = receipts[product]
            key = (task, "--revision", str(generation))
            controller("approve", *key, "--by", "fixture")
            claim = controller("claim", *key)["token"]
            result_file = self.root / "result.json"
            result = {"schema": 1, "task": task, "revision": generation,
                      "deliverable": f"destination-{seq}"}
            if product == "D3":
                result_file.write_text(json.dumps(dict(result, revision=2)), encoding="utf-8")
                refusal = controller("accept", *key, "--token", claim,
                                     "--result", str(result_file), expected=2)
                self.assertEqual(refusal, "result task or revision mismatch")
            result_file.write_text(json.dumps(result), encoding="utf-8")
            controller("accept", *key, "--token", claim, "--result", str(result_file))
        status = [(task["id"], task["state"], task["receipt"])
                  for task in controller("status")["tasks"]]
        self.assertEqual(status, [("D", "completed", "destination-2"),
                                  ("I", "completed", "destination-1")])
