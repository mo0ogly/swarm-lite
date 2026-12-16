"""Portable RETEX counterexamples; no claims about the historical client."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class RetexCounterexamples(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="retex-synthetic-")
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.root = Path(__file__).resolve().parents[1]
        self.db = base / "demo.sqlite3"
        self.plan = base / "plan.json"
        self.plan.write_text(json.dumps({"schema": 1, "tasks": [
            dict(id=name, revision=1, objective=f"Fixture {name}",
                 expected_delivery="Synthetic receipt", depends_on=deps)
            for name, deps in (("prepare", []), ("review", ["prepare"]),
                               ("independent", []), ("final-human", ["review"]))
        ]}), encoding="utf-8")
        self.run_cli("init", str(self.plan))

    def run_cli(self, verb, *args, exit_code=0):
        proc = subprocess.run(
            [sys.executable, "-B", "-m", "swarm_lite.controller", "--db",
             str(self.db), verb, *args],
            cwd=self.root, stdin=subprocess.DEVNULL, capture_output=True,
            encoding="utf-8", timeout=15, check=False)
        self.assertEqual(proc.returncode, exit_code, (verb, proc.stdout, proc.stderr))
        if exit_code:
            self.assertFalse(proc.stdout, "refusal must not return a result payload")
            self.assertTrue(proc.stderr.strip(), "refusal must explain itself")
            return None
        self.assertFalse(proc.stderr)
        return json.loads(proc.stdout)

    def task(self, name):
        return next(t for t in self.run_cli("status")["tasks"] if t["id"] == name)

    def op(self, verb, name, *args, **kwargs):
        return self.run_cli(verb, name, "--revision", "1", *args, **kwargs)

    def approve(self, name):
        self.op("approve", name, "--by", "fixture-operator")

    def complete(self, name):
        token = self.op("claim", name)["token"]
        receipt = "fixture-" + name
        self.op("complete", name, "--token", token, "--receipt", receipt)
        return token, receipt

    def test_completed_receipt_is_not_replayed_or_replaced(self):
        self.approve("prepare")
        token, receipt = self.complete("prepare")
        before = self.task("prepare")
        self.assertEqual((before["state"], before["receipt"]), ("completed", receipt))
        self.op("claim", "prepare", exit_code=2)
        for value in (receipt, "fixture:overwrite"):
            self.op("complete", "prepare", "--token", token, "--receipt", value, exit_code=2)
        self.assertEqual(self.task("prepare"), before)

    def test_revocation_removes_authority_for_unclaimed_task(self):
        self.approve("prepare")
        self.assertEqual(self.task("prepare")["state"], "ready")
        self.op("revoke", "prepare", "--by", "fixture-operator")
        revoked = self.task("prepare")
        self.assertNotEqual(revoked["state"], "ready")
        for _ in range(2):
            self.op("claim", "prepare", exit_code=2)
        self.assertEqual(self.task("prepare"), revoked)
        self.assertIsNone(revoked["receipt"])

    def test_uncertain_branch_does_not_block_independent_authorized_work(self):
        for name in ("prepare", "review", "independent"):
            self.approve(name)
        token = self.op("claim", "prepare")["token"]
        waiting = self.task("prepare")
        self.assertEqual(waiting["state"], "claimed")
        self.assertIsNone(waiting["receipt"])
        self.assertEqual(self.task("review")["state"], "blocked")
        self.op("unknown", "prepare", "--token", token, "--reason", "No fixture receipt")
        uncertain = self.task("prepare")
        self.assertEqual(uncertain["state"], "unknown")
        self.assertEqual(uncertain["uncertainty"], "No fixture receipt")
        self.op("claim", "prepare", exit_code=2)
        self.op("claim", "review", exit_code=2)
        _, receipt = self.complete("independent")
        self.assertEqual(self.task("independent")["receipt"], receipt)
        self.assertEqual(self.task("prepare"), uncertain)
        self.assertEqual(self.task("review")["state"], "blocked")

    def test_prepared_envelope_is_not_dispatch_or_receipt(self):
        for name in ("prepare", "review"):
            self.approve(name)
        _, receipt = self.complete("prepare")
        token = self.op("claim", "review")["token"]
        old = self.task("review")
        self.assertEqual((old["state"], old["receipt"]), ("claimed", None))
        envelope = self.op("prepare", "review", "--token", token)
        self.assertEqual(envelope["upstream"], [
            {"task": "prepare", "revision": 1, "receipt": receipt}
        ])
        self.assertNotIn("token", envelope)
        self.assertEqual(self.op("prepare", "review", "--token", token), envelope)
        self.assertEqual(self.task("review"), old)

    def test_foreign_revision_receipt_does_not_close_claim(self):
        self.approve("prepare")
        token = self.op("claim", "prepare")["token"]
        old = self.task("prepare")
        result = self.plan.with_name("result.json")
        for task, revision in (("prepare", 2), ("review", 1)):
            result.write_text(json.dumps({"schema": 1, "task": task,
                                          "revision": revision, "deliverable": "fixture"}), encoding="utf-8")
            self.op("accept", "prepare", "--token", token, "--result", str(result), exit_code=2)
            self.assertEqual(self.task("prepare"), old)
        result.write_text(json.dumps({"schema": 1, "task": "prepare",
                                      "revision": 1, "deliverable": "fixture"}), encoding="utf-8")
        self.op("accept", "prepare", "--token", token, "--result", str(result))
        self.assertEqual((self.task("prepare")["state"], self.task("prepare")["receipt"]),
                         ("completed", "fixture"))

    def test_upstream_receipt_does_not_imply_final_approval_or_effect(self):
        self.approve("prepare")
        self.approve("review")
        self.complete("prepare")
        self.complete("review")
        final = self.task("final-human")
        self.assertEqual(final["state"], "awaiting_approval")
        self.assertIsNone(final["receipt"])
        self.op("claim", "final-human", exit_code=2)
        self.assertEqual(self.task("final-human"), final)
        self.approve("final-human")
        approved = self.task("final-human")
        self.assertEqual(approved["state"], "ready")
        self.assertIsNone(approved["receipt"])


if __name__ == "__main__":
    unittest.main()
