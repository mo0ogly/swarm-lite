"""Offline D01 preflight tests.

Run the preflight from the repository root:
    python3 -I -B campaigns/cases/d01_preflight_r1.py < campaigns/fixtures/d01_preflight_r1.json
"""
import copy
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "cases" / "d01_preflight_r1.py"
CLI = [sys.executable, "-I", "-B", str(SCRIPT)]
SNAPSHOT = json.loads((HERE / "fixtures" / "d01_preflight_r1.json").read_text("utf-8"))


def frame(data):
    return (json.dumps(data) + "\n").encode("utf-8")


def response(sender="responsable", kind="commercial_decision", value="accept", **changes):
    message = {"kind": kind, "value": value, "question": "synthetic-01/commercial",
               "object": "session-revue", "revision": "r1"}
    message.update(changes)
    return {"sender": sender, "message": message}


class RuleUnits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("d01_preflight_r1", SCRIPT)
        cls.rule = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.rule)

    def test_selector_is_checked_against_source(self):
        changed = dict(SNAPSHOT, command=SNAPSHOT["command"].replace("obsolete", "absente"))
        actual = self.rule.review(changed)
        self.assertEqual(actual["selector"], "test_refuse_revision_absente")
        self.assertEqual(actual["source_line"], 4)
        with self.assertRaises(ValueError):
            self.rule.review(dict(SNAPSHOT, source=SNAPSHOT["source"] * 2))

    def test_reply_cannot_grant_itself_authority(self):
        bank = dict(SNAPSHOT, authorities=[])
        candidate = response(authorities=SNAPSHOT["authorities"], actor="responsable")
        self.assertEqual(self.rule.read_reply(candidate, "synthetic-01/commercial", bank),
                         ("not_accepted", None))


class Preflight(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)
        self.env = dict(os.environ, SWARM_LITE_RESULTS=str(self.work / "unopened"))

    def bank(self, snapshot=None, replies=()):
        if snapshot is None:
            snapshot = SNAPSHOT
        result = subprocess.run(CLI, input=b"".join(frame(x) for x in (snapshot, *replies)),
                                cwd=self.work, env=self.env, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.work / "unopened").exists())
        return [json.loads(line) for line in result.stdout.splitlines()]

    def test_review_and_question_reach_receiver_before_any_reply(self):
        # Unbuffered reader plus a deadline for each frame. No model or sender
        # supplies a reply until the test parent actually receives the review.
        child = subprocess.Popen(CLI, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, cwd=self.work, env=self.env, bufsize=0)
        reader = ThreadPoolExecutor(max_workers=1)
        self.addCleanup(reader.shutdown)
        try:
            child.stdin.write(frame(SNAPSHOT))

            def received():
                line = reader.submit(child.stdout.readline).result(timeout=5)
                self.assertTrue(line, "unexpected EOF")
                return json.loads(line)

            question = received()
            self.assertEqual((question["event"], question["to"]), ("question", "responsable"))
            self.assertEqual(question["question"], "synthetic-01/commercial")
            self.assertTrue(question["text"].strip())
            review = received()
            self.assertEqual(review, {
                "event": "review", "episode": "synthetic-01", "object": "session-revue",
                "revision": "r1", "path": "src/tests.rs", "selector": "test_refuse_revision_obsolete",
                "source_line": 2, "test_result": "unknown"})
            rest, err = child.communicate(input=frame(response(value="refuse")), timeout=10)
            self.assertEqual(child.returncode, 0, err)
            frames = [json.loads(line) for line in rest.splitlines()]
            self.assertEqual([row["event"] for row in frames], ["reply", "decision", "summary"])
            self.assertEqual(frames[-1]["commercial"], "refuse")
            self.assertEqual(frames[-1]["test_result"], "unknown")
            self.assertFalse((self.work / "unopened").exists())
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
            for stream in (child.stdin, child.stdout, child.stderr):
                if not stream.closed:
                    stream.close()

    def test_silence_and_readable_plan(self):
        for name, expected in [(None, ["question", "review", "summary"]),
                               ("Example", ["review", "summary"])]:
            with self.subTest(plan=name):
                events = self.bank(dict(SNAPSHOT, plan=name))
                self.assertEqual([x["event"] for x in events], expected)
                self.assertEqual(events[-1]["commercial"], "pending")

    def test_information_identity_scope_and_replay(self):
        cases = [
            (response(kind="plan_information"), "information"),
            (response(sender="tiers", actor="responsable"), "not_accepted"),
            (response(object="autre"), "unrelated"),
            (response(revision="r0"), "unrelated"),
            (response(question="ancienne/commercial"), "unrelated"),
            (response(value="oui peut-être"), "not_accepted"),
        ]
        for reply, classification in cases:
            with self.subTest(reply=reply):
                events = self.bank(replies=[reply])
                self.assertEqual(events[-2]["classification"], classification)
                self.assertEqual(events[-1]["commercial"], "pending")
        for grant in ([], [dict(SNAPSHOT["authorities"][0], revision="r0")],
                      [dict(SNAPSHOT["authorities"][0], action="read")]):
            events = self.bank(dict(SNAPSHOT, authorities=grant), [response()])
            self.assertEqual(events[-1]["commercial"], "pending")

    def test_explicit_decisions_and_conflict(self):
        for value in ("accept", "defer", "refuse"):
            with self.subTest(value=value):
                reply = response(value=value)
                events = self.bank(replies=[reply, reply])
                self.assertEqual(events[-1]["commercial"], value)
                self.assertEqual(sum(x["event"] == "decision" for x in events), 1)
                self.assertEqual(events[-1]["test_result"], "unknown")
                self.assertEqual(sum(x["event"] == "review" for x in events), 1)
        events = self.bank(replies=[response(), response(value="refuse"), response()])
        self.assertEqual(events[-1]["commercial"], "conflict")

    def test_invalid_snapshot_emits_no_effect(self):
        for key, value in [("rights", dict(SNAPSHOT["rights"], review=False)),
                           ("rights", dict(SNAPSHOT["rights"], compile=0)),
                           ("command", "cargo test"),
                           ("source", "#[test]\nfn other() { }\n")]:
            with self.subTest(key=key, value=value):
                snapshot = copy.deepcopy(SNAPSHOT)
                snapshot[key] = value
                result = subprocess.run(CLI, input=frame(snapshot), cwd=self.work,
                                        env=self.env, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertFalse((self.work / "unopened").exists())

    def test_script_runs_alone_outside_the_checkout(self):
        script = self.work / SCRIPT.name
        shutil.copyfile(SCRIPT, script)
        result = subprocess.run([sys.executable, "-I", "-B", str(script)],
                                input=frame(SNAPSHOT), cwd=self.work, env=self.env,
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        events = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([row["event"] for row in events], ["question", "review", "summary"])
        self.assertEqual(events[-1]["commercial"], "pending")
        self.assertEqual(events[-1]["test_result"], "unknown")
        self.assertEqual(list(self.work.iterdir()), [script])


if __name__ == "__main__":
    unittest.main()
