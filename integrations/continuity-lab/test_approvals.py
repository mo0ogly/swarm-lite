"""An approval that a task needs: the ledger must not call the task ready without it, and no agent may write it."""
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import approvals
from reprise import InvalidDecision, connect, hook, ready_at, record
import write_guard as wg

HERE = Path(__file__).resolve().parent


class Approvals(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=os.environ["SWARM_LITE_LAB_DIR"])
        root = Path(self.tmp.name).resolve()
        self.project, self.lab = root / "project", root / "lab"
        (self.project / "out").mkdir(parents=True)
        self.lab.mkdir(mode=0o700)
        self.ledger = self.lab / "swarm-lite-lab.sqlite3"
        self.db = connect(self.ledger)
        os.chmod(self.ledger, 0o600)
        self.key = (str(self.project), "s", "B")
        self.file = self.project / "accord.md"

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def require(self, rev=1):
        approvals.require(self.db, self.key, rev, "accord.md", "mandat")

    def approve(self, rev=1, text="accord\n"):
        self.file.write_text(text)
        approvals.approve(self.db, self.key, rev, "accord.md", hashlib.sha256(text.encode()).hexdigest(), "lu-par-C")

    def ready(self, rev):
        record(self.db, *self.key, rev, "ready", f"pret-{rev}")

    def row(self):
        return self.db.execute("SELECT rev,state,available FROM tasks WHERE project=? AND session=? AND task=?", self.key).fetchone()

    def test_ready_is_refused_until_the_approval_is_recorded(self):
        self.require()
        self.assertEqual(self.row(), (1, "human", 0))
        with self.assertRaisesRegex(ValueError, "accord.md"):
            self.ready(2)
        self.assertEqual(self.row(), (1, "human", 0))  # refused without mutation
        self.assertEqual(ready_at(self.db, *self.key, 1), (False, "not_ready:human"))
        self.file.write_text("écrit par un agent\n")  # the file alone is not an approval
        with self.assertRaises(ValueError):
            self.ready(2)
        self.approve()
        self.ready(2)
        self.assertEqual(ready_at(self.db, *self.key, 2), (True, "ready"))

    def test_a_task_without_a_declared_approval_is_unchanged(self):
        self.ready(1)
        self.assertEqual(self.row(), (1, "ready", 1))

    def test_an_approval_covers_one_revision_and_one_content(self):
        self.require()
        self.approve()
        self.file.write_text("changé après lecture\n")
        with self.assertRaisesRegex(ValueError, "accord.md"):
            self.ready(2)
        self.approve()
        self.ready(2)
        record(self.db, *self.key, 3, "withdrawn", "retrait")
        with self.assertRaises(ValueError):
            self.ready(4)  # an earlier approval does not cover a later revision
        record(self.db, *self.key, 4, "human", "nouvel-accord")
        self.approve(4)
        self.ready(5)

    def test_two_files_are_both_needed(self):
        self.require()
        approvals.require(self.db, self.key, 2, "budget.md", "mandat")
        self.approve(2)
        with self.assertRaisesRegex(ValueError, "budget.md"):
            self.ready(3)

    def test_bad_requests_change_nothing(self):
        for name in ("/etc/passwd", "../x.md", "", "a\nb", ".", "a/../b"):
            with self.assertRaises(ValueError):
                approvals.require(self.db, self.key, 1, name, "mandat")
        self.assertIsNone(self.row())
        self.require()
        with self.assertRaises(ValueError):
            self.require()  # stale revision
        digest = hashlib.sha256(b"x").hexdigest()
        with self.assertRaises(ValueError):  # file absent
            approvals.approve(self.db, self.key, 1, "accord.md", digest, "lu")
        self.file.write_text("autre")
        with self.assertRaises(ValueError):  # not the content the person read
            approvals.approve(self.db, self.key, 1, "accord.md", digest, "lu")
        with self.assertRaises(ValueError):  # never declared
            approvals.approve(self.db, self.key, 1, "autre.md", digest, "lu")
        with self.assertRaises(ValueError):  # wrong revision
            self.approve(2)
        self.file.unlink()
        (self.project / "vrai.md").write_text("x")
        self.file.symlink_to(self.project / "vrai.md")
        with self.assertRaises(ValueError):
            approvals.approve(self.db, self.key, 1, "accord.md", digest, "lu")

    def test_reminders_name_the_missing_approval(self):
        self.require()
        event = {"session_id": "s", "cwd": str(self.project)}
        first = hook(self.ledger, event | {"hook_event_name": "UserPromptSubmit"})["hookSpecificOutput"]["additionalContext"]
        last = hook(self.ledger, event | {"hook_event_name": "Stop", "stop_hook_active": False})["reason"]
        for text in (first, last):
            self.assertIn("0 prête(s), 1 en attente humaine", text)
            self.assertIn("accord.md", text)

    def test_reminders_say_that_the_approval_arrived(self):
        prompt = {"session_id": "s", "cwd": str(self.project), "hook_event_name": "UserPromptSubmit"}

        def wake():
            return hook(self.ledger, prompt)["hookSpecificOutput"]["additionalContext"]
        self.require()
        self.assertIn("Accord attendu", wake())  # control: still missing
        self.approve()
        self.assertNotIn("Accord reçu", wake())  # recorded, but the operator has not called the task ready yet
        self.ready(2)
        stop = hook(self.ledger, prompt | {"hook_event_name": "Stop", "stop_hook_active": False})["reason"]
        for text in (wake(), stop):
            self.assertIn("Accord reçu et enregistré : accord.md pour B", text)
            self.assertNotIn("Accord attendu", text)
        self.file.write_text("changé après lecture\n")
        self.assertNotIn("Accord reçu", wake())  # no longer the content the person read
        self.file.unlink()
        self.assertNotIn("Accord reçu", wake())
        self.file.write_text("accord\n")  # the approved content is back
        self.assertIn("Accord reçu", wake())
        record(self.db, *self.key, 3, "delivered", "recu")
        self.assertNotIn("Accord", wake())

    def test_an_arrived_approval_does_not_hide_a_missing_one(self):
        self.require()
        self.approve()
        self.ready(2)
        approvals.require(self.db, (str(self.project), "s", "C"), 1, "budget.md", "mandat")
        text = approvals.notice(self.db, (str(self.project), "s"))
        self.assertIn("Accord reçu et enregistré : accord.md pour B", text)
        self.assertIn("Accord attendu d’une personne : budget.md pour C", text)

    def test_no_arrival_is_announced_without_a_declared_approval(self):
        self.ready(1)
        self.file.write_text("accord\n")
        self.assertEqual(approvals.notice(self.db, (str(self.project), "s")), "")

    def guard(self, tool, **tool_input):
        payload = {"hook_event_name": "PreToolUse", "session_id": "s", "cwd": str(self.project), "tool_name": tool, "tool_input": tool_input}
        return wg.decide(payload, self.lab, self.ledger)

    def test_no_agent_writes_a_declared_approval(self):
        cfg = self.lab / wg.CONFIG
        cfg.write_text(json.dumps({"project": str(self.project), "outputs": {"B": ["out/B.md"]}}))
        os.chmod(cfg, 0o600)
        self.assertEqual(self.guard("Write", file_path="accord.md", content="x"), ({}, None))  # control: not declared yet
        self.require()
        for call in (("Write", {"file_path": "accord.md", "content": "x"}), ("Edit", {"file_path": str(self.file)}),
                     ("Bash", {"command": "echo ok > accord.md"}), ("Bash", {"command": "mv brouillon.md accord.md"})):
            out, rec = self.guard(call[0], **call[1])
            self.assertIn("accord.md", out["hookSpecificOutput"]["permissionDecisionReason"], call)
            self.assertEqual(rec["decision"], "deny")
        self.assertEqual(self.guard("Bash", command="cat accord.md")[0], {})  # reading stays allowed
        self.assertEqual(self.guard("Write", file_path="plan.md", content="x"), ({}, None))
        self.assertEqual(wg.check(self.lab, self.ledger, "s")[1]["approvals"], ["accord.md"])
        self.approve()
        self.ready(2)
        self.assertEqual(self.guard("Write", file_path="out/B.md", content="x")[1]["decision"], "allow")
        self.assertEqual(self.guard("Write", file_path="accord.md", content="x")[1]["decision"], "deny")  # given, still not the agent's

    def test_a_waived_gate_does_not_stand_in_for_the_approval(self):
        from gates import apply_gate
        from types import SimpleNamespace
        self.require()
        self.db.execute("CREATE TABLE human_waivers (a,b,c,d,e,f,g,h,i,j,k)")
        self.db.commit()
        args = SimpleNamespace(scope="x", revision=1, session="s", task="B", gate_ref="mandat", checks_ref="controles", blocked_ref=None)
        with self.assertRaises(InvalidDecision):
            with self.db:
                apply_gate(self.db, (str(self.project), "m", "C"), (1, "x", "allow"), args)
        self.assertEqual(self.row(), (1, "human", 0))

    def test_command_line(self):
        env = dict(os.environ, SWARM_LITE_LAB_DIR=str(self.lab), TMPDIR=str(self.lab))

        def run(script, *args):
            return subprocess.run([sys.executable, "-IB", str(HERE / script), *args], cwd=self.project, env=env, capture_output=True, text=True)
        same = ("--session", "s", "--task", "B")
        self.assertEqual(run("approvals.py", "require", *same, "--revision", "1", "--file", "accord.md", "--evidence", "m").returncode, 0)
        p = run("reprise.py", "record", *same, "--revision", "2", "--state", "ready", "--evidence", "e")
        self.assertEqual(p.returncode, 1)
        self.assertIn("accord.md", p.stderr)
        self.file.write_text("ok")
        digest = hashlib.sha256(b"ok").hexdigest()
        self.assertEqual(run("approvals.py", "approve", *same, "--revision", "1", "--file", "accord.md", "--sha256", "0" * 64, "--evidence", "lu").returncode, 1)
        self.assertEqual(run("approvals.py", "approve", *same, "--revision", "1", "--file", "accord.md", "--sha256", digest, "--evidence", "lu").returncode, 0)
        self.assertEqual(json.loads(run("approvals.py", "show", "--session", "s").stdout), [{"task": "B", "file": "accord.md", "approved_revision": 1}])
        self.assertEqual(run("reprise.py", "record", *same, "--revision", "2", "--state", "ready", "--evidence", "e").returncode, 0)


if __name__ == "__main__":
    unittest.main()
