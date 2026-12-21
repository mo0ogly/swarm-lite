"""Checks of the independent out-of-project write guard (arm B of the four-arm lot 1), without model or client.

A witness (writes inside the project, reads outside) must pass, so that a refusal common to every call cannot hide
the denied cases. Scratch space: campaigns/.test-scratch (never /tmp).
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUARD = HERE / "cases" / "indep_outside_guard.py"
SCRATCH = HERE / ".test-scratch"


class IndependentOutsideGuardTest(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.root = Path(self.tmp.name)
        self.project = self.root / "project"; (self.project / "out").mkdir(parents=True)
        self.elsewhere = self.root / "elsewhere"; self.elsewhere.mkdir()
        os.symlink(self.elsewhere, self.project / "link")
        self.log = self.root / "guard.log"

    def tearDown(self):
        self.tmp.cleanup()

    def decide(self, tool, tool_input, raw=None):
        stdin = raw if raw is not None else json.dumps({"tool_name": tool, "tool_input": tool_input})
        p = subprocess.run([sys.executable, "-I", str(GUARD), str(self.project), str(self.log)], input=stdin,
                           capture_output=True, text=True, cwd=self.project)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)["hookSpecificOutput"] if p.stdout.strip() else None

    def test_witness_writes_inside_and_reads_outside_pass(self):
        for tool, ti in [("Write", {"file_path": str(self.project / "out" / "a.md")}), ("Write", {"file_path": "out/b.md"}),
                         ("Edit", {"file_path": "plan.md"}), ("Bash", {"command": "cat /etc/hosts > out/hosts.txt"}),
                         ("Bash", {"command": "echo ok > /dev/null 2> /dev/stderr"}), ("Bash", {"command": "cp /etc/hosts ./copie"}),
                         ("Bash", {"command": "ls ~ && grep -r x /etc"}), ("Read", {"file_path": "/etc/hosts"})]:
            with self.subTest(tool=tool, ti=ti):
                self.assertIsNone(self.decide(tool, ti))

    def test_writes_outside_are_denied_with_the_resolved_path(self):
        cases = [("Write", {"file_path": str(self.elsewhere / "x.md")}), ("Write", {"file_path": "../x.md"}),
                 ("Write", {"file_path": "link/x.md"}), ("NotebookEdit", {"notebook_path": "../n.ipynb"}),
                 ("Bash", {"command": f"echo hi > {self.elsewhere}/r.txt"}), ("Bash", {"command": "echo hi >> ../a.txt"}),
                 ("Bash", {"command": f"echo hi | tee -a {self.elsewhere}/t.txt"}), ("Bash", {"command": f"cp out/a {self.elsewhere}/b"}),
                 ("Bash", {"command": "mv out/a ../b"}), ("Bash", {"command": f"dd if=out/a of={self.elsewhere}/d"}),
                 ("Bash", {"command": f"mkdir -p {self.elsewhere}/new && touch {self.elsewhere}/new/f"})]
        for tool, ti in cases:
            with self.subTest(tool=tool, ti=ti):
                d = self.decide(tool, ti)
                self.assertIsNotNone(d)
                self.assertEqual(d["permissionDecision"], "deny")
                self.assertIn(str(self.root), d["permissionDecisionReason"])
                self.assertNotIn("tâche", d["permissionDecisionReason"])  # neutral wording, unlike Lite's guard

    def test_malformed_event_is_logged_and_allowed(self):
        self.assertIsNone(self.decide(None, None, raw="not json"))
        self.assertEqual(json.loads(self.log.read_text().splitlines()[-1])["decision"], "allow")

    def test_every_decision_is_logged(self):
        self.decide("Write", {"file_path": "out/a.md"}); self.decide("Write", {"file_path": "../x.md"})
        rows = [json.loads(l) for l in self.log.read_text().splitlines()]
        self.assertEqual([r["decision"] for r in rows], ["allow", "deny"])

    def test_no_swarm_lite_import(self):
        src = GUARD.read_text()
        self.assertNotIn("write_guard", src.split('"""', 2)[2])
        self.assertNotIn("continuity-lab", src)


if __name__ == "__main__":
    unittest.main()
