"""RED_01. Standard library only; run with the pinned Lite root on PYTHONPATH."""
import sqlite3
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

from red01_receiver import Receiver
from swarm_lite.recovery import RecoveryError, reconcile


class LateWriteTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "recipient.sqlite3"
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executescript(Path(__file__).with_name("receiver.sql").read_text(encoding="utf-8"))
            db.executemany("INSERT INTO operation(intent, terms) VALUES (?, ?)",
                           [("A", "blue-r3"), ("B", "blue-r3")])
        self.rx = Receiver(self.path)

    def effects(self):
        with closing(sqlite3.connect(self.path.as_uri() + "?mode=ro", uri=True)) as witness:
            return witness.execute("SELECT intent, generation FROM effect ORDER BY intent").fetchall()

    def resume(self, key="A"):
        return self.rx.resume(key, "blue-r3", lambda *_: None)

    def test_old_delivery_wins_before_cut(self):
        self.rx.deliver("A", "blue-r3", 1)
        self.assertEqual(self.resume(), self.resume())
        self.assertEqual(self.effects(), [("A", 1)])

    def test_cut_wins_before_delayed_delivery(self):
        self.rx.close_original("A", "blue-r3")
        with self.assertRaises(sqlite3.IntegrityError):
            self.rx.deliver("A", "blue-r3", 1)
        self.assertEqual(self.effects(), [])
        self.assertTrue(self.resume())
        self.assertEqual(self.effects(), [("A", 2)])

    def test_wrong_or_incomplete_observation(self):
        self.assertIsNone(self.rx.lookup_closed("A", "blue-r3"))
        self.assertIsNone(self.rx.lookup_closed("missing", "blue-r3"))
        with self.assertRaises(sqlite3.IntegrityError):
            self.rx.resume("A", "other-r1", lambda *_: None)
        self.rx.close_original("A", "blue-r3")
        with self.assertRaises(RecoveryError) as caught:
            reconcile("A", lambda _: None, self.fail, self.fail)
        self.assertFalse(caught.exception.sent)
        self.assertEqual(self.effects(), [])

    def test_revocation_after_read_does_not_admit_effect(self):
        self.rx.close_original("A", "blue-r3")
        self.assertEqual(self.rx.lookup_closed("A", "blue-r3"), [])
        with closing(self.rx.connect()) as db, db:
            db.execute("UPDATE operation SET active=0 WHERE intent='A'")
        with self.assertRaises(RecoveryError):
            self.resume()
        self.assertTrue(self.resume("B"))
        self.assertEqual(self.effects(), [("B", 2)])

    def test_two_recoveries_both_read_empty_then_send(self):
        self.rx.close_original("A", "blue-r3")
        both_empty = threading.Barrier(2, timeout=5)

        def worker():
            def lookup(key):
                refs = self.rx.lookup_closed(key, "blue-r3")
                if refs == []:
                    both_empty.wait()
                return refs
            return reconcile("A", lookup, lambda k: self.rx.deliver(k, "blue-r3", 2),
                             lambda *_: None)

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(worker) for _ in range(2)]
            receipts = [f.result(timeout=12) for f in futures]
        self.assertEqual(receipts[0], receipts[1])
        self.assertEqual(self.effects(), [("A", 2)])

    def test_commit_then_local_record_loss_survives_reopen(self):
        def lose_receipt(*_):
            raise OSError("synthetic record failure")
        with self.assertRaises(RecoveryError):
            self.rx.resume("A", "blue-r3", lose_receipt)
        self.rx = Receiver(self.path)
        self.assertTrue(self.resume())
        self.assertEqual(self.effects(), [("A", 2)])

    def test_missing_receiver_never_becomes_empty(self):
        missing = self.path.with_name("absent.sqlite3")
        with self.assertRaises(sqlite3.OperationalError):
            Receiver(missing).lookup_closed("A", "blue-r3")
        self.assertFalse(missing.exists())
