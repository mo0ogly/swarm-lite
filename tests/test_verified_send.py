"""The sending command, run as a real process against a small recipient kept in a file. Synthetic data, no network."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]

# The recipient. ``world.json``: effects [operation], late [[operation, attempt]], closed {operation: attempt}, mode of the programs.
# It refuses an attempt whose number is not above the last one closed for that operation, whenever this attempt arrives.
RECIPIENT = '''
import json, pathlib, sys, time
do, op, *rest = sys.argv[1:]
n = int(rest[0]) if rest else 1
f = pathlib.Path("world.json"); w = json.loads(f.read_text())
with open("calls.txt", "a") as log: log.write(do + "\\n")
mode = w["mode"].get(do, "")
if mode == "slow": time.sleep(30)
if mode == "fail": sys.exit(4)
if mode == "garbage": print("private-detail"); sys.exit(0)
if mode == "hold" and not pathlib.Path("held").exists():  # the first send: started, but nothing has reached the recipient yet
    pathlib.Path("held").touch()
    while not pathlib.Path("go").exists(): time.sleep(0.05)
    w = json.loads(f.read_text())
if do == "lookup":
    print("null" if mode == "mute" else json.dumps([f"R-{i}" for i, e in enumerate(w["effects"], 1) if e == op]))
elif do == "close":
    if mode != "no": w["closed"][op] = max(n, w["closed"].get(op, 0))
    print("true" if mode != "no" else "false")
elif mode == "lost":
    w["late"].append([op, n])
elif n <= w["closed"].get(op, 0) and not w["unfenced"]:
    sys.exit(6)
else:
    w["effects"].append(op); print("ignored")
if do != "lookup": f.write_text(json.dumps(w))
if mode == "after": sys.exit(5)
'''


class VerifiedSend(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        (self.dir / "recipient.py").write_text(RECIPIENT, encoding="utf-8")
        self.world(effects=[], late=[], closed={}, mode={}, unfenced=False)
        self.configure()
        self.assertEqual((0, {"journal": "created"}), self.cli("init")[:2])

    def world(self, **changes):
        """Read the recipient's state, after changing it when asked."""
        f = self.dir / "world.json"
        state = (json.loads(f.read_text()) if f.exists() else {}) | changes
        f.write_text(json.dumps(state))
        return state

    def configure(self, close=True, **changes):
        def program(name, *more):
            return [sys.executable, "-I", "-B", "recipient.py", name, "{operation}", *more]
        cfg = {"schema": 1, "journal": "sends.sqlite3", "seconds": 20, "lookup": program("lookup"), "send": program("send", "{attempt}"),
               "close": program("close", "{attempt}") if close else None} | changes
        (self.dir / "config.json").write_text(json.dumps(cfg), encoding="utf-8")

    def cli(self, command, *args):
        """(exit code, printed JSON or None, stderr)"""
        done = subprocess.run([sys.executable, "-B", "-m", "swarm_lite.verified_send", command, str(self.dir / "config.json"), *args],
                              cwd=ROOT, capture_output=True, text=True, timeout=60)
        return done.returncode, json.loads(done.stdout) if done.stdout else None, done.stderr.strip()

    def confirmed(self, reference, sent, operation="A"):
        told = {} if sent else {"note": "This call sent nothing: the recipient already had this operation. Report it as already received, not as sent."}
        self.assertEqual((0, {"operation": operation, "state": "confirmed", "reference": reference, "sent": sent} | told, ""), self.cli("run", operation))

    def suspended(self, reason, *, sent=False, cause=None):
        self.assertEqual((3, {"operation": "A", "state": "suspended", "reason": reason, "sent": sent, "cause": cause}, ""), self.cli("run", "A"))

    def land(self):
        """What was on its way arrives; the recipient refuses the attempts that it has closed."""
        w = self.world()
        self.world(effects=w["effects"] + [op for op, n in w["late"] if n > w["closed"].get(op, 0)], late=[])

    def attempts(self, rows):
        """Write these attempts in the journal, as an interrupted call would have left them."""
        with closing(sqlite3.connect(self.dir / "sends.sqlite3")) as db, db:
            db.executemany("INSERT INTO attempts VALUES (?, ?)", rows)

    def calls(self):
        f = self.dir / "calls.txt"
        return f.read_text().split() if f.exists() else []

    def test_first_send_then_the_same_effect_is_found(self):
        self.confirmed("R-1", True)
        self.confirmed("R-1", False)
        self.assertEqual(["A"], self.world()["effects"])
        self.assertEqual(["lookup", "lookup", "send", "lookup", "lookup"], self.calls())

    def test_an_effect_of_an_earlier_session_is_found_without_a_send(self):
        self.world(effects=["A"])
        self.confirmed("R-1", False)
        self.assertEqual(["lookup"], self.calls())

    def test_a_distinct_operation_is_sent(self):
        self.world(effects=["A"])
        self.confirmed("R-2", True, operation="B")

    def test_an_attempt_still_on_its_way_is_never_doubled(self):
        for close, reason in ((False, "an earlier attempt may still take effect"), (True, None)):
            with self.subTest(close=close):
                self.setUp()
                self.configure(close=close)
                self.world(mode={"send": "lost"})  # accepted, not visible yet
                self.suspended("effect not confirmed after send", sent=True)
                self.world(mode={})
                if close:  # the recipient refuses the late one from now on: one more send is due
                    self.confirmed("R-1", True)
                else:
                    self.suspended(reason)
                    self.assertEqual(1, self.calls().count("send"))
                self.land()
                self.assertEqual(["A"], self.world()["effects"])
                self.confirmed("R-1", False)

    def overlap(self):
        """A first call is held after its attempt is recorded and before anything leaves; a second call runs to its end; then the
        first one goes on. Return the first call's (exit code, JSON)."""
        self.world(mode={"send": "hold"})
        first = subprocess.Popen([sys.executable, "-B", "-m", "swarm_lite.verified_send", "run", str(self.dir / "config.json"), "A"],
                                 cwd=ROOT, stdout=subprocess.PIPE, text=True)
        try:
            while "send" not in self.calls():
                self.assertIsNone(first.poll(), "the first call ended before its send")
                time.sleep(0.05)
            self.confirmed("R-1", True)
            (self.dir / "go").touch()
            out = first.communicate(timeout=60)[0]
        finally:
            (self.dir / "go").touch()
            first.kill()
            first.wait()
        return first.returncode, json.loads(out)

    def test_a_call_still_in_progress_cannot_send_after_its_closure(self):
        code, out = self.overlap()
        self.assertEqual((3, "send failed, outcome unknown", "send: exit 6"), (code, out["reason"], out["cause"]))
        self.assertEqual(["A"], self.world()["effects"])
        self.confirmed("R-1", False)

    def test_the_protection_comes_from_the_recipient(self):
        """Known limit: a recipient that says "closed" and does not refuse the closed number still gets two effects."""
        self.world(unfenced=True)
        code, out = self.overlap()
        self.assertEqual((3, "several receipts for one operation"), (code, out["reason"]))
        self.assertEqual(["A", "A"], self.world()["effects"])

    def test_without_closure_a_call_in_progress_suspends_the_other(self):
        self.configure(close=False)
        self.attempts([("A", 1)])
        self.suspended("an earlier attempt may still take effect")
        self.assertNotIn("send", self.calls())

    def test_an_attempt_recorded_then_interrupted_is_treated_as_sent(self):
        """The journal cannot tell whether the program had started: it never assumes that it had not."""
        self.attempts([("A", 1)])
        self.configure(close=False)
        self.suspended("an earlier attempt may still take effect")
        self.configure()
        self.confirmed("R-1", True)  # attempt 1 is closed, attempt 2 is sent
        self.assertEqual({"A": 1}, self.world()["closed"])

    def test_closing_one_operation_leaves_the_others_alone(self):
        self.world(late=[["B", 1]])
        self.attempts([("A", 1), ("B", 1)])
        self.confirmed("R-1", True)
        self.assertEqual([["B", 1]], self.world()["late"])
        self.land()
        self.confirmed("R-2", False, operation="B")
        self.assertEqual(["A", "B"], self.world()["effects"])

    def test_a_replaced_journal_is_outside_what_can_be_seen(self):
        """Known limit: a valid but older journal looks like the right one. Its continuity is the operator's responsibility."""
        self.world(mode={"send": "lost"})
        self.suspended("effect not confirmed after send", sent=True)
        (self.dir / "sends.sqlite3").unlink()
        self.cli("init")
        self.world(mode={})
        self.confirmed("R-1", True)
        self.land()
        self.assertEqual(["A", "A"], self.world()["effects"])
        self.suspended("several receipts for one operation")

    def test_the_recipient_must_say_closed(self):
        self.world(mode={"send": "lost"})
        self.suspended("effect not confirmed after send", sent=True)
        for mode, reason, cause in (("no", "an earlier attempt may still take effect", None), ("fail", "closure check failed", "close: exit 4"),
                                    ("garbage", "closure check failed", "close: answer is not JSON")):
            with self.subTest(mode=mode):
                self.world(mode={"close": mode})
                self.suspended(reason, cause=cause)
        self.assertEqual(1, self.calls().count("send"))

    def test_an_uncertain_recipient_suspends(self):
        for mode, reason, cause in (("mute", "recipient did not answer", None), ("fail", "recipient lookup failed", "lookup: exit 4"),
                                    ("garbage", "recipient lookup failed", "lookup: answer is not JSON")):
            with self.subTest(mode=mode):
                self.world(mode={"lookup": mode})
                self.suspended(reason, cause=cause)
        self.world(effects=["A", "A"], mode={})
        self.suspended("several receipts for one operation")
        self.assertNotIn("send", self.calls())

    def test_a_send_that_fails_after_its_effect_is_recovered(self):
        self.world(mode={"send": "after"})
        self.suspended("send failed, outcome unknown", sent=True, cause="send: exit 5")
        self.confirmed("R-1", False)

    def test_a_program_out_of_time_has_an_unknown_outcome(self):
        self.configure(close=False, seconds=1)
        self.world(mode={"send": "slow"})
        self.suspended("send failed, outcome unknown", sent=True, cause="send: out of time")
        self.configure(close=False)
        self.world(mode={})
        self.suspended("an earlier attempt may still take effect")

    def test_a_program_that_did_not_start_leaves_no_attempt(self):
        self.configure(close=False, send=["./absent-program", "{operation}", "{attempt}"])
        self.suspended("sending program not started", cause="send: not started")
        self.configure(close=False)
        self.confirmed("R-1", True)

    def test_a_confirmed_effect_that_disappears_is_not_sent_again(self):
        self.confirmed("R-1", True)
        self.world(effects=[])
        self.suspended("the recipient no longer shows a confirmed effect")
        self.world(effects=["B", "A"])
        self.suspended("receipt not recorded", cause="ValueError")
        self.assertEqual(1, self.calls().count("send"))

    def test_calls_at_the_same_time_send_once(self):
        with ThreadPoolExecutor(4) as pool:
            codes = [code for code, _, _ in pool.map(lambda _: self.cli("run", "A"), range(4))]
        self.assertLessEqual(set(codes), {0, 3})
        self.assertEqual(1, self.calls().count("send"))
        self.confirmed("R-1", False)

    def test_a_missing_journal_is_never_read_as_empty(self):
        (self.dir / "sends.sqlite3").unlink()
        self.assertEqual((2, None, "journal missing or unreadable"), self.cli("run", "A"))
        self.assertFalse((self.dir / "sends.sqlite3").exists())
        (self.dir / "sends.sqlite3").write_text("")
        self.assertEqual((2, None, "journal missing or unreadable"), self.cli("run", "A"))
        self.assertEqual((2, None, "journal already exists"), self.cli("init"))
        self.assertEqual([], self.calls())

    def test_an_invalid_configuration_runs_nothing(self):
        for changes in ({"schema": 2}, {"schema": True}, {"seconds": 0}, {"seconds": True}, {"journal": ""}, {"lookup": []}, {"lookup": ["ask"]},
                        {"send": "send {operation}"}, {"send": ["{operation}"]}, {"send": ["send", "{operation}"]}, {"extra": 1}):
            with self.subTest(changes=changes):
                self.configure(**changes)
                code, out, err = self.cli("run", "A")
                self.assertEqual((2, None), (code, out))
                self.assertTrue(err)
        for close in ([], False, "close", ["close", "{operation}"]):
            with self.subTest(close=close):
                self.configure()
                config = self.dir / "config.json"
                config.write_text(json.dumps(json.loads(config.read_text()) | {"close": close}))
                self.assertEqual((2, None), self.cli("run", "A")[:2])
        self.configure()
        self.assertEqual((2, None, "invalid operation identifier"), self.cli("run", "a b"))
        self.assertEqual([], self.calls())


if __name__ == "__main__":
    unittest.main()
