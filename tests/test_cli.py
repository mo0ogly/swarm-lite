"""Regression tests through the public module entry point, using synthetic data."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
KINDS = ("event_accepted", "decision_recorded", "action_observed", "effect_confirmed")


def event(id, kind=0, parent=None, **extra):
    return dict(schema=1, id=id, task="demo", revision=1, kind=KINDS[kind], parent=parent) | extra


def trace(*events):
    return b"".join(json.dumps(e).encode() + b"\n" for e in events)


def invoke(command, source="-", data=b"", task="demo", revision="1"):
    args = [sys.executable, "-B", "-m", "swarm_lite", command, source]
    if command == "summarize":
        args += ["--task", task, "--revision", revision]
    return subprocess.run(args, cwd=ROOT, input=data, capture_output=True, timeout=10)


class TestCli(unittest.TestCase):
    def output(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(result.stderr)
        return json.loads(result.stdout)

    def rejected(self, result, detail):
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)
        self.assertIn(detail.encode(), result.stderr)

    def test_file_validation(self):
        self.assertEqual(self.output(invoke("validate", "examples/catalogue.jsonl"))["unique_events"], 3)

    def test_every_prefix(self):
        chain = [event(str(i), i, str(i-1) if i else None) for i in range(4)]
        for count, state in enumerate(("unknown",) + KINDS):
            with self.subTest(state=state):
                out = self.output(invoke("summarize", data=trace(*chain[:count])))
                self.assertEqual(out["state"], state)
                self.assertEqual(out["unknown_reason"], "no_events" if count == 0 else None)
                self.assertEqual(out["meaning"], "declared_records_only_not_independent_verification")

    def test_repeated_record(self):
        raw = trace(event("a"), event("b", 1, "a"), event("a"), event("b", 1, "a"))
        out = self.output(invoke("summarize", data=raw))
        self.assertEqual(out["duplicates_input"], 2)
        self.assertEqual(out["counts"]["event_accepted"], 1)
        self.assertEqual(out["state"], "decision_recorded")

    def test_competing_branches(self):
        raw = trace(event("a"), event("b", 1, "a"), event("c", 1, "a"), event("d", 2, "c"))
        out = self.output(invoke("summarize", data=raw))
        self.assertEqual((out["state"], out["unknown_reason"]), ("unknown", "multiple_branches"))

    def test_conflicting_repeat(self):
        self.rejected(invoke("validate", data=trace(event("a"), event("a", revision=2))),
                      "conflicting event id")

    def test_future_or_wrong_stage_parent(self):
        for entries in [(event("b", 1, "a"), event("a")), (event("a"), event("b", 2, "a"))]:
            with self.subTest(entries=entries):
                self.rejected(invoke("validate", data=trace(*entries)), "missing or incompatible parent")

    def test_cross_task_or_revision_parent(self):
        for extra in [{"revision": 2}, {"task": "other"}]:
            with self.subTest(extra=extra):
                self.rejected(invoke("validate", data=trace(event("a"), event("b", 1, "a", **extra))),
                              "parent task/revision mismatch")

    def test_strict_schema(self):
        for record in [event("a", schema=True), event("a", revision=True), event("a", payload="redacted"),
                       (event("a") | {"kind": "other"}), event("a", parent="b"), event("a", revision=2**31)]:
            with self.subTest(record=record):
                self.rejected(invoke("validate", data=trace(record)), "schema mismatch")

    def test_duplicate_keys_and_invalid_utf8(self):
        for raw in [b'{"schema": 1, "schema": 1}\n', b"\xff\n"]:
            self.rejected(invoke("validate", data=raw), "invalid JSON record")

    def test_limits(self):
        self.rejected(invoke("validate", data=b" " * 16385), "size limit exceeded")
        self.rejected(invoke("validate", data=trace(event("a")) * 10001), "record limit exceeded")

    def test_input_errors_do_not_echo_file_name_or_records(self):
        file_missing = invoke("validate", "synth-private-missing")
        self.rejected(file_missing, "input unavailable")
        self.assertNotIn(b"synth-private-missing", file_missing.stderr)
        bad = invoke("validate", data=b"not-valid-JSON-with-synthetic-marker\n")
        self.rejected(bad, "invalid JSON record")
        self.assertNotIn(b"synthetic-marker", bad.stderr)

    def test_directory_refusal(self):
        self.rejected(invoke("validate", "examples"), "expected a regular file")

    def test_filtering_revision(self):
        out = self.output(invoke("summarize", data=trace(event("a")), revision="2"))
        self.assertEqual((out["state"], out["unknown_reason"]), ("unknown", "no_events"))
