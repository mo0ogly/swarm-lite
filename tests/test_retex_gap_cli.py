"""CLI regression at the local controller boundary; no native restart or effect."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class RetexGapCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="retex-gap-cli-")
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.root = Path(__file__).resolve().parents[1]
        self.db = base / "demo.sqlite3"
        plan = base / "plan.json"
        plan.write_text(json.dumps({"schema": 1, "tasks": [
            {"id": task, "revision": 1, "objective": "Synthetic room catalogue",
             "expected_delivery": "Fictitious reference", "depends_on": dependencies}
            for task, dependencies in (("prepare", []), ("review", ["prepare"]))
        ]}), encoding="utf-8")
        self.cli("init", str(plan))

    def cli(self, command, *args, error=None):
        output = subprocess.run(
            [sys.executable, "-B", "-m", "swarm_lite.controller", "--db",
             str(self.db), command, *args],
            cwd=self.root, stdin=subprocess.DEVNULL, capture_output=True,
            encoding="utf-8", timeout=15, check=False,
        )
        self.assertEqual(output.returncode, 2 if error else 0, output.stderr)
        if error:
            self.assertEqual(output.stdout, "")
            self.assertIn(error, output.stderr)
            return
        self.assertEqual(output.stderr, "")
        return json.loads(output.stdout)

    def call(self, command, task, *args, **kwargs):
        return self.cli(command, task, "--revision", "1", *args, **kwargs)

    def approve(self, task):
        self.call("approve", task, "--by", "fixture-operator")

    def snapshot(self):
        return self.cli("status")

    def state(self, task):
        return next(t["state"] for t in self.snapshot()["tasks"] if t["id"] == task)

    def test_a_fresh_cli_observes_ready_but_does_not_dispatch(self):
        for task in ("prepare", "review"):
            self.approve(task)
        token = self.call("claim", "prepare")["token"]
        self.call("complete", "prepare", "--token", token, "--receipt", "fixture-input")
        before = self.snapshot()
        self.assertEqual(self.state("review"), "ready")
        self.assertEqual(self.snapshot(), before)
        self.call("claim", "review")
        self.assertEqual(self.state("review"), "claimed")
        after = self.snapshot()
        self.call("claim", "review", error="task is not ready")
        self.assertEqual(self.snapshot(), after)

    def test_post_claim_revocation_is_not_supported(self):
        self.approve("prepare")
        self.call("claim", "prepare")
        before = self.snapshot()
        self.call("revoke", "prepare", "--by", "fixture-operator",
                  error="approval cannot change after claim")
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.state("prepare"), "claimed")

    def test_no_late_completion_or_second_claim_after_unknown(self):
        for task in ("prepare", "review"):
            self.approve(task)
        token = self.call("claim", "prepare")["token"]
        self.call("unknown", "prepare", "--token", token, "--reason", "Fixture receipt missing")
        self.assertEqual((self.state("prepare"), self.state("review")), ("unknown", "blocked"))
        before = self.snapshot()
        self.call("complete", "prepare", "--token", token, "--receipt", "late-unverified-label",
                  error="active matching claim required")
        self.call("claim", "prepare", error="task is not ready")
        self.call("claim", "review", error="task is not ready")
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
