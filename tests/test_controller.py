"""Integration tests of the manual controller against disposable SQLite ledgers."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


def task(key, deps=()):
    return dict(id=key, revision=1, objective=f"Review synthetic item {key}",
                expected_delivery=f"Fictitious receipt {key}", depends_on=list(deps))


class TestController(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name).resolve()
        self.db = self.path / "state.sqlite"
        self.plan = self.path / "plan.json"

    def run_cli(self, command, *args):
        return subprocess.run([sys.executable, "-B", "-m", "swarm_lite.controller",
                               "--db", str(self.db), command, *args],
                              capture_output=True, timeout=15)

    def invoke(self, command, *args, rejected=False):
        result = self.run_cli(command, *args)
        if rejected:
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertFalse(result.stdout)
            self.assertTrue(result.stderr)
            return result
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(result.stderr)
        return json.loads(result.stdout)

    def initialize(self):
        self.plan.write_text(json.dumps(dict(schema=1, tasks=[task("a"), task("b", ["a"])])),
                             encoding="utf-8")
        self.assertEqual(self.invoke("init", str(self.plan)), {"initialized": 2})

    def call_task(self, command, key="a", *extra, revision="1", rejected=False):
        return self.invoke(command, key, "--revision", revision, *extra, rejected=rejected)

    def status(self):
        return {r["id"]: r for r in self.invoke("status")["tasks"]}

    def test_explicit_approval_dependency_revision_and_receipt(self):
        self.initialize()
        self.call_task("claim", rejected=True)
        self.call_task("approve", "b", "--by", "operator")
        self.call_task("claim", "b", rejected=True)
        self.assertEqual(self.status()["b"]["blockers"], ["a"])
        self.call_task("approve", "a", "--by", "operator", revision="2", rejected=True)
        self.call_task("approve", "a", "--by", "operator")
        token = self.call_task("claim")["token"]
        self.assertNotIn(token, json.dumps(self.status()))
        self.call_task("claim", rejected=True)
        self.call_task("complete", "a", "--token", token, "--receipt", "synthetic",
                       revision="2", rejected=True)
        wrong = ("f" if token[0] != "f" else "0") + token[1:]
        self.call_task("complete", "a", "--token", wrong, "--receipt", "synthetic", rejected=True)
        self.call_task("complete", "a", "--token", token, "--receipt", "  ", rejected=True)
        self.call_task("complete", "a", "--token", token, "--receipt", "receipt-a")
        self.call_task("complete", "a", "--token", token, "--receipt", "replacement", rejected=True)
        state = self.status()
        self.assertEqual(state["a"]["receipt"], "receipt-a")
        self.assertEqual(state["b"]["state"], "ready")
        self.assertEqual(self.call_task("claim", "b")["state"], "claimed")

    def test_revocation_logged_and_refused_after_claim(self):
        self.initialize()
        self.call_task("revoke", "a", "--by", "operator", rejected=True)
        self.call_task("approve", "a", "--by", "operator")
        self.call_task("revoke", "a", "--by", "reviewer")
        self.call_task("claim", rejected=True)
        self.assertEqual(self.status()["a"]["state"], "awaiting_approval")
        self.call_task("approve", "a", "--by", "operator")
        self.call_task("claim")
        self.call_task("revoke", "a", "--by", "reviewer", rejected=True)
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT decision,label FROM approval_log ORDER BY seq").fetchall(),
                             [("approve", "operator"), ("revoke", "reviewer"), ("approve", "operator")])

    def test_unknown_does_not_retry_or_unlock_dependents(self):
        self.initialize()
        self.call_task("approve", "a", "--by", "operator")
        token = self.call_task("claim")["token"]
        self.assertEqual(self.status()["a"]["reason"], "receipt_not_recorded_no_retry")
        self.call_task("unknown", "a", "--token", token, "--reason", "No receipt observed")
        self.call_task("claim", rejected=True)
        self.call_task("complete", "a", "--token", token, "--receipt", "late", rejected=True)
        self.assertEqual(self.status()["a"]["state"], "unknown")
        self.assertEqual(self.status()["b"]["state"], "blocked")

    def doubtful(self):
        """Task a approved, claimed, then marked unknown; return its first claim token."""
        self.initialize()
        self.call_task("approve", "a", "--by", "operator")
        token = self.call_task("claim")["token"]
        self.call_task("unknown", "a", "--token", token, "--reason", "No receipt observed")
        return token

    def test_proof_of_no_effect_reopens_and_old_claim_stays_dead(self):
        """20 Dec 2026: an unknown task had no way out, even with a proof that nothing was done (H04: goal 1/8)."""
        old = self.doubtful()
        self.assertEqual(self.call_task("reconcile", "a", "--outcome", "no_effect", "--evidence", "obs-1", "--by", "operator"),
                         {"id": "a", "revision": 1, "state": "ready", "outcome": "no_effect"})
        new = self.call_task("claim")["token"]
        self.call_task("complete", "a", "--token", old, "--receipt", "late", rejected=True)
        self.call_task("complete", "a", "--token", new, "--receipt", "receipt-a")
        self.assertEqual(self.status()["a"]["state"], "completed")
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT decision,label FROM approval_log ORDER BY seq").fetchall()[-1],
                             ("reconcile:no_effect:obs-1", "operator"))

    def test_proof_of_effect_completes_without_replay(self):
        self.doubtful()
        self.call_task("reconcile", "a", "--outcome", "effect", "--evidence", "receipt-a", "--by", "operator")
        state = self.status()
        self.assertEqual((state["a"]["state"], state["a"]["receipt"], state["b"]["blockers"]), ("completed", "receipt-a", []))
        self.call_task("claim", rejected=True)

    def test_reconcile_refused_without_doubt_or_proof(self):
        self.initialize()
        good = ("--outcome", "no_effect", "--evidence", "obs-1", "--by", "operator")
        self.call_task("reconcile", "a", *good, rejected=True)           # never claimed
        self.call_task("approve", "a", "--by", "operator")
        token = self.call_task("claim")["token"]
        self.call_task("reconcile", "a", *good, rejected=True)           # claimed, not declared unknown
        self.call_task("unknown", "a", "--token", token, "--reason", "No receipt observed")
        self.call_task("reconcile", "a", *good, revision="2", rejected=True)
        self.call_task("reconcile", "a", "--outcome", "maybe", "--evidence", "obs-1", "--by", "operator", rejected=True)
        self.call_task("reconcile", "a", "--outcome", "no_effect", "--evidence", " ", "--by", "operator", rejected=True)
        self.assertEqual(self.status()["a"]["state"], "unknown")

    def test_concurrent_claim_and_persistence(self):
        self.initialize()
        self.call_task("approve", "a", "--by", "operator")
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: self.run_cli("claim", "a", "--revision", "1"), range(8)))
        self.assertEqual(sorted(r.returncode for r in results), [0] + [2] * 7)
        for result in results:
            if result.returncode == 2:
                self.assertIn(b"task is not ready", result.stderr)
        self.invoke("init", str(self.plan), rejected=True)
        self.assertEqual(self.status()["a"]["state"], "claimed")

    def test_reject_invalid_plans_before_creating_database(self):
        cases = [
            {"schema": True, "tasks": [task("a")]},
            {"schema": 1, "tasks": [task("a", ["b"])]},
            {"schema": 1, "tasks": [task("a", ["b"]), task("b", ["a"])]},
            {"schema": 1, "tasks": [task("a"), task("a")]},
            {"schema": 1, "tasks": [task("a"), task("b", ["a", "a"])]},
            {"schema": 1, "tasks": [task("a") | {"revision": True}]},
            {"schema": 1, "tasks": [task("a") | {"expected_delivery": "x"*513}]},
            {"schema": 1, "tasks": [task("a") | {"objective": "bad\nnewline"}]},
            {"schema": 1, "tasks": [task("a") | {"command": "ignored"}]},
        ]
        for data in [json.dumps(case) for case in cases] + ['{"schema":1,"schema":1,"tasks":[]}']:
            with self.subTest(data=data[:80]):
                self.plan.write_text(data, encoding="utf-8")
                self.invoke("init", str(self.plan), rejected=True)
                self.assertFalse(self.db.exists())

    def test_status_never_creates_and_errors_do_not_echo_secret_argument(self):
        self.invoke("status", rejected=True)
        self.assertFalse(self.db.exists())
        self.initialize()
        result = self.call_task("complete", "a", "--token", "synthetic-sensitive-marker",
                                "--receipt", "dummy", rejected=True)
        self.assertNotIn(b"synthetic-sensitive-marker", result.stderr)
        result = self.call_task("claim", revision="synthetic-sensitive-marker", rejected=True)
        self.assertNotIn(b"synthetic-sensitive-marker", result.stderr)

    def test_worker_envelope_and_structured_receipt(self):
        self.initialize()
        self.call_task("prepare", "a", "--token", "0"*64, rejected=True)
        self.call_task("approve", "a", "--by", "operator")
        token = self.call_task("claim", "a")["token"]
        envelope = self.call_task("prepare", "a", "--token", token)
        self.assertEqual(envelope, {"schema": 1, "task": "a", "revision": 1,
                                    "objective": "Review synthetic item a",
                                    "expected_delivery": "Fictitious receipt a", "upstream": []})
        self.assertEqual(self.call_task("prepare", "a", "--token", token), envelope)
        self.assertEqual(self.status()["a"]["state"], "claimed")
        result = self.path / "result.json"
        response = dict(schema=1, task="a", revision=1, deliverable="artifact-a")
        for patch in ({"task": "b"}, {"revision": 2}, {"sha256": "fake"},
                      {"deliverable": "../file"}, {"schema": True}):
            result.write_text(json.dumps(response | patch), encoding="utf-8")
            self.call_task("accept", "a", "--token", token, "--result", str(result), rejected=True)
            self.assertEqual(self.status()["a"]["state"], "claimed")
        for data in (b" " * 4097, b'{"revision":1,"revision":2}', b'\xff'):
            result.write_bytes(data)
            self.call_task("accept", "a", "--token", token, "--result", str(result), rejected=True)
        result.write_text(json.dumps(response), encoding="utf-8")
        wrong = ("f" if token[0] != "f" else "0") + token[1:]
        self.call_task("accept", "a", "--token", wrong, "--result", str(result), rejected=True)
        self.call_task("accept", "a", "--token", token, "--result", str(result))
        self.call_task("accept", "a", "--token", token, "--result", str(result), rejected=True)
        self.call_task("prepare", "a", "--token", token, rejected=True)
        self.assertEqual(self.status()["a"]["receipt"], "artifact-a")
        self.call_task("approve", "b", "--by", "operator")
        token_b = self.call_task("claim", "b")["token"]
        envelope_b = self.call_task("prepare", "b", "--token", token_b)
        self.assertEqual(envelope_b["upstream"], [{"task": "a", "revision": 1, "receipt": "artifact-a"}])
        self.assertNotIn(token, json.dumps(envelope_b))
        self.assertNotIn(token_b, json.dumps(envelope_b))

    def test_a_result_of_another_format_is_refused_and_kept(self):
        """A decisive field the reader does not know must never be dropped in silence: the whole result is refused."""
        self.initialize()
        self.call_task("approve", "a", "--by", "operator")
        token = self.call_task("claim")["token"]
        good, path = dict(schema=1, task="a", revision=1, deliverable="artifact-a"), Path(self.plan).with_name("result-format.json")
        others = {"later version": good | {"schema": 2}, "unknown field": good | {"review_required": True},
                  "later version and its field": good | {"schema": 2, "review_required": True},
                  "no version": {k: v for k, v in good.items() if k != "schema"}}
        for name, result in others.items():
            with self.subTest(name=name):
                path.write_text(json.dumps(result), encoding="utf-8")
                before = path.read_bytes()
                r = self.call_task("accept", "a", "--token", token, "--result", str(path), rejected=True)
                self.assertIn(b"invalid result schema", r.stderr)
                self.assertEqual("claimed", self.status()["a"]["state"])
                self.assertEqual(before, path.read_bytes())
        path.write_text(json.dumps(good), encoding="utf-8")
        self.call_task("accept", "a", "--token", token, "--result", str(path))  # the witness: the known format goes through

    def test_worker_envelope_rejects_non_reference_manual_receipt(self):
        self.initialize()
        self.call_task("approve", "a", "--by", "operator")
        token = self.call_task("claim", "a")["token"]
        self.call_task("complete", "a", "--token", token, "--receipt", "manual receipt text")
        self.call_task("approve", "b", "--by", "operator")
        token_b = self.call_task("claim", "b")["token"]
        result = self.call_task("prepare", "b", "--token", token_b, rejected=True)
        self.assertNotIn(b"manual receipt text", result.stderr)
