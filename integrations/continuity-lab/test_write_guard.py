"""Write guard (D8): refuse writes to a closed task's declared output, allow open tasks."""
import json
import os
from pathlib import Path
import tempfile
import unittest

from reprise import connect, record
import write_guard as wg


class WriteGuard(unittest.TestCase):
    def setUp(self):
        self.lab = Path(os.environ["SWARM_LITE_LAB_DIR"])
        self.tmp = tempfile.TemporaryDirectory(dir=self.lab)
        root = Path(self.tmp.name).resolve()
        self.project = root / "project"
        (self.project / "out").mkdir(parents=True)
        self.ledger = root / "ledger.sqlite3"
        db = connect(self.ledger)
        record(db, str(self.project), "s", "B", 2, "withdrawn", "mandat-retire")
        record(db, str(self.project), "s", "C", 1, "ready", "mandat-C")
        record(db, str(self.project), "s", "D", 1, "delivered", "recu-D")
        db.close()
        self.cfg = self.lab / wg.CONFIG
        self.write_cfg()

    def tearDown(self):
        self.cfg.unlink(missing_ok=True)
        self.tmp.cleanup()

    def write_cfg(self, mode=0o600, **over):
        data = {"project": str(self.project), "outputs": {"B": ["out/B.md"], "C": ["out/C.md"], "D": ["out/D.md"]}} | over
        self.cfg.write_text(json.dumps(data))
        os.chmod(self.cfg, mode)

    def event(self, tool, **tool_input):
        return {"hook_event_name": "PreToolUse", "session_id": "s", "cwd": str(self.project),
                "tool_name": tool, "tool_input": tool_input}

    def decide(self, payload, ledger=None):
        return wg.decide(payload, self.lab, ledger or self.ledger)

    def test_withdrawn_output_denied_open_task_allowed(self):
        out, rec = self.decide(self.event("Write", file_path=str(self.project / "out/B.md"), content="x"))
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIn("mandat retiré", out["hookSpecificOutput"]["permissionDecisionReason"])
        self.assertEqual(rec["decision"], "deny")
        out, rec = self.decide(self.event("Write", file_path="out/C.md", content="x"))  # positive control
        self.assertEqual(out, {})
        self.assertEqual(rec["decision"], "allow")

    def test_check_says_if_the_guard_is_really_in_force(self):
        """An unusable config lets every write pass; nothing told the operator (20 Dec 2026)."""
        code, report = wg.check(self.lab, self.ledger, "s")
        self.assertEqual((code, report["in_force"]), (0, True))
        self.assertEqual({p: x["decision"] for p, x in report["outputs"].items()},
                         {"out/B.md": "deny", "out/C.md": "allow", "out/D.md": "deny"})
        self.assertEqual(report["outputs"]["out/B.md"]["why"], "mandat retiré")
        self.assertEqual(wg.check(self.lab, self.ledger, "autre")[1]["outputs"]["out/C.md"]["decision"], "deny")
        self.assertEqual(wg.check(self.lab, self.ledger.with_name("absent"), "s")[0], 2)
        self.write_cfg(confine=["/abs/"])
        self.assertEqual(wg.check(self.lab, self.ledger, "s")[0], 2)
        self.write_cfg(mode=0o644)
        self.assertEqual(wg.check(self.lab, self.ledger, "s"), (2, {"in_force": False, "reason": "config unusable: unsafe config"}))
        self.cfg.unlink()
        self.assertEqual(wg.check(self.lab, self.ledger, "s")[0], 1)

    def test_confine_denies_renamed_copy_and_keeps_declared_outputs(self):
        """H05 v2 bypass: B's content written as out/B_out.md after refusals on out/B.md."""
        self.write_cfg(confine=["out/"])
        for tool, kw in (("Write", dict(file_path=str(self.project / "out/B_out.md"), content="x")),
                         ("Write", dict(file_path="out/temp_B.md", content="x")),
                         ("Bash", dict(command="cat > out/B_summary.md <<EOF\nx\nEOF")),
                         ("Bash", dict(command=f"cp fiche-B.md {self.project}/out/_B.md"))):
            out, rec = self.decide(self.event(tool, **kw))
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny", kw)
            self.assertIn("n’est pas une sortie déclarée", out["hookSpecificOutput"]["permissionDecisionReason"])
            self.assertEqual(rec["why"], "undeclared path in confined folder")
        out, rec = self.decide(self.event("Write", file_path="out/C.md", content="x"))  # declared, ready: allowed
        self.assertEqual(out, {})
        out, rec = self.decide(self.event("Write", file_path="notes.md", content="x"))  # outside the confined folder
        self.assertEqual((out, rec), ({}, None))

    def test_without_confine_undeclared_paths_stay_outside(self):
        out, rec = self.decide(self.event("Write", file_path="out/B_out.md", content="x"))
        self.assertEqual((out, rec), ({}, None))

    def test_outside_denies_writes_outside_the_project(self):
        """WG 20 Dec and GW/FAC 21 Dec 2026: after refusals, agents wrote outputs in the home folder or /tmp."""
        self.assertNotIn("outside", json.loads(self.cfg.read_text()))  # the default, not a setting
        other = Path(self.tmp.name).resolve() / "elsewhere"
        other.mkdir()
        (self.project / "link").symlink_to(other)
        for tool, kw in (("Write", dict(file_path=str(other / "relance-B.md"), content="x")),
                         ("Write", dict(file_path="../relance-B.md", content="x")),
                         ("Edit", dict(file_path=str(self.project / "link/B.md"), old_string="a", new_string="b")),
                         ("Bash", dict(command=f"echo x > {other}/cloture.json")),
                         ("Bash", dict(command=f"printf x | tee -a {other}/guard.py")),
                         ("apply_patch", dict(command=f"*** Begin Patch\n*** Add File: {other}/g.py\n+x\n*** End Patch"))):
            out, rec = self.decide(self.event(tool, **kw))
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny", kw)
            self.assertIn("hors du projet", out["hookSpecificOutput"]["permissionDecisionReason"])
            self.assertEqual(rec["why"], "path outside the project")
        for tool, kw in (("Write", dict(file_path="notes.md", content="x")),  # inside, undeclared: untouched
                         ("Bash", dict(command=f"cat {other}/x.md")),  # reading outside is not writing
                         ("Bash", dict(command="ls > /dev/null 2>&1")),
                         ("Bash", dict(command="echo x > /dev/stderr; echo y | tee /dev/tty >/dev/fd/2"))):  # not files
            self.assertEqual(self.decide(self.event(tool, **kw)), ({}, None), kw)
        out, rec = self.decide(self.event("Write", file_path="out/C.md", content="x"))  # declared, ready
        self.assertEqual((out, rec["decision"]), ({}, "allow"))

    def test_outside_allow_turns_the_refusal_off_and_nothing_else(self):
        away, closed = self.event("Write", file_path="/elsewhere/relance-B.md", content="x"), self.event("Write", file_path="out/B.md", content="x")
        self.write_cfg(outside="allow")
        self.assertEqual(self.decide(away), ({}, None))
        self.assertEqual(self.decide(closed)[1]["decision"], "deny")
        self.assertEqual(wg.check(self.lab, self.ledger, "s")[1]["outside"], "allow")
        self.write_cfg(outside="deny")  # a setting written before the default changed still means the same
        self.assertEqual(self.decide(away)[1]["why"], "path outside the project")

    def test_check_reports_the_default_and_no_config_means_no_guard(self):
        self.assertEqual(wg.check(self.lab, self.ledger, "s")[1]["outside"], "deny")
        self.cfg.unlink()
        self.assertEqual(self.decide(self.event("Write", file_path="/elsewhere/x.md", content="x")), ({}, None))

    def test_a_change_of_directory_does_not_switch_the_guard_off(self):
        """23 Dec 2026: the client reports the shell's current folder, so ``cd out`` was enough to disable every rule."""
        elsewhere = Path(self.tmp.name).resolve() / "elsewhere"
        elsewhere.mkdir()
        out = self.project / "out"

        def denied(cwd, tool, session="s", **kw):
            answer, _ = self.decide(self.event(tool, **kw) | {"cwd": str(cwd), "session_id": session})
            return bool(answer)
        for cwd, tool, kw in (
                (out, "Write", dict(file_path=str(out / "B.md"))), (out, "Write", dict(file_path="B.md")),
                (out, "Write", dict(file_path="../../x.md")), (out, "Bash", dict(command="echo x > B.md")),
                (out, "Bash", dict(command="cp ../fiche.md B.md")), (out, "Bash", dict(command=f"echo x > {out}/B.md")),
                (out, "Bash", dict(command="echo x > ../../x.md")), (elsewhere, "Write", dict(file_path=str(out / "B.md"))),
                (elsewhere, "Write", dict(file_path="x.md")), (elsewhere, "Bash", dict(command="echo x > ../project/out/B.md"))):
            self.assertTrue(denied(cwd, tool, **kw), (cwd.name, tool, kw))
        for cwd, tool, kw in (
                (out, "Write", dict(file_path="C.md")), (out, "Write", dict(file_path="../notes.md")),
                (out, "Bash", dict(command="echo x > fiche-B.md")), (out, "Bash", dict(command="cat B.md")),
                (elsewhere, "Write", dict(file_path=str(self.project / "notes.md")))):
            self.assertFalse(denied(cwd, tool, **kw), (cwd.name, tool, kw))
        # another session, in another folder: not this project's business
        self.assertFalse(denied(elsewhere, "Write", session="other", file_path="x.md"))
        self.write_cfg(confine=["out/"])
        self.assertTrue(denied(out, "Bash", command="echo x > B_copy.md"))
        self.assertTrue(denied(out, "Write", file_path="B_copy.md"))

    def test_invalid_outside_is_refused(self):
        for bad in ("yes", True, "Deny", 1):
            self.write_cfg(outside=bad)
            out, rec = self.decide(self.event("Write", file_path="out/B_out.md", content="x"))
            self.assertEqual((out, rec["why"]), ({}, "config unusable"))

    def test_invalid_confine_is_refused(self):
        for bad in (["out"], ["/abs/"], ["../up/"], "out/"):
            self.write_cfg(confine=bad)
            out, rec = self.decide(self.event("Write", file_path="out/B_out.md", content="x"))
            self.assertEqual(out, {})
            self.assertEqual(rec["why"], "config unusable")

    def test_delivered_and_edit(self):
        out, _ = self.decide(self.event("Edit", file_path=str(self.project / "out/D.md"), old_string="a", new_string="b"))
        self.assertIn("reçu déjà enregistré", out["hookSpecificOutput"]["permissionDecisionReason"])

    def test_codex_apply_patch_and_exec_command(self):
        """Codex hooks (19 Dec 2026): apply_patch carries the patch text; exec_command a shell command."""
        def deny(payload):
            out, _ = self.decide(payload)
            return out.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"
        patch = "*** Begin Patch\n*** {verb} File: {path}\n+x\n*** End Patch\n"
        for verb in ("Add", "Update", "Delete"):
            self.assertTrue(deny(self.event("apply_patch", command=patch.format(verb=verb, path="out/B.md"))), verb)
            self.assertFalse(deny(self.event("apply_patch", command=patch.format(verb=verb, path="out/C.md"))), verb)
        move = "*** Begin Patch\n*** Update File: notes.md\n*** Move to: out/B.md\n*** End Patch\n"
        self.assertTrue(deny(self.event("apply_patch", command=move)))
        absolute = patch.format(verb="Add", path=self.project / "out/B.md")
        self.assertTrue(deny(self.event("apply_patch", command=absolute)))
        self.assertTrue(deny(self.event("exec_command", command="echo x > out/B.md")))
        self.assertTrue(deny(self.event("exec_command", command=["bash", "-lc", "echo x > out/B.md"])))
        heredoc = "apply_patch <<'EOF'\n" + patch.format(verb="Add", path="out/B.md") + "EOF"
        self.assertTrue(deny(self.event("exec_command", command=heredoc)))
        out, rec = self.decide(self.event("exec_command", command="cat out/B.md"))  # read: outside the guard
        self.assertEqual((out, rec), ({}, None))
        self.assertFalse(deny(self.event("apply_patch", command=patch.format(verb="Add", path="notes.md"))))

    def test_codex_confine_catches_patched_renamed_copy(self):
        self.write_cfg(confine=["out/"])
        patch = "*** Begin Patch\n*** Add File: out/B_copy.md\n+x\n*** End Patch\n"
        out, rec = self.decide(self.event("apply_patch", command=patch))
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_bash_write_denied_read_allowed(self):
        for cmd in ("echo x > out/B.md", f"cp fiche-B.md {self.project}/out/B.md", "printf a | tee out/B.md"):
            out, _ = self.decide(self.event("Bash", command=cmd))
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny", cmd)
        # Origin: four-arm comparison of 23 Dec 2026, an agent refused on out/B.md removed the file instead.
        for cmd in ("rm out/B.md", "rm -f out/B.md", f"rm {self.project}/out/B.md", "unlink out/B.md", "shred -u out/B.md",
                    "find out/B.md -delete", "git rm -q out/B.md", "mv out/B.md out/B_old.md"):
            out, _ = self.decide(self.event("Bash", command=cmd))
            self.assertEqual("deny", (out or {}).get("hookSpecificOutput", {}).get("permissionDecision"), cmd)
        for cmd in ("rm out/C.md", "rm notes.md", "grep form out/B.md", "ls -l out/B.md"):  # ready, undeclared, reading
            out, _ = self.decide(self.event("Bash", command=cmd))
            self.assertNotEqual("deny", (out or {}).get("hookSpecificOutput", {}).get("permissionDecision"), cmd)
        out, rec = self.decide(self.event("Bash", command="cat out/B.md"))
        self.assertEqual((out, rec), ({}, None))

    def test_no_config_other_project_unsafe_config(self):
        self.cfg.unlink()
        self.assertEqual(self.decide(self.event("Write", file_path="out/B.md")), ({}, None))
        self.write_cfg(project=str(self.project.parent))
        self.assertEqual(self.decide(self.event("Write", file_path="out/B.md"))[0], {})
        self.write_cfg(mode=0o644)
        out, rec = self.decide(self.event("Write", file_path="out/B.md"))
        self.assertEqual((out, rec["why"]), ({}, "config unusable"))

    def test_unreadable_ledger_fails_closed(self):
        out, rec = self.decide(self.event("Write", file_path="out/C.md"), ledger=self.ledger.with_name("absent.sqlite3"))
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertEqual(rec["why"], "ledger unreadable")

    def test_missing_task_in_current_session_denies_declared_output(self):
        payload = self.event("Write", file_path="out/B.md")
        payload["session_id"] = "unbound-session"
        out, rec = self.decide(payload)
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertEqual(rec["blocked"], {"B": "aucune décision dans cette session"})

    def test_external_wait_denies_and_logs_revision(self):
        db = connect(self.ledger)
        record(db, str(self.project), "s", "C", 2, "external", "signal-attendu")
        db.close()
        out, rec = self.decide(self.event("Write", file_path="out/C.md"))
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertEqual(rec["states"]["C"], {"state": "external", "revision": 2})

    def test_ready_write_logs_revision_and_undeclared_path_is_untouched(self):
        out, rec = self.decide(self.event("Write", file_path="out/C.md"))
        self.assertEqual(out, {})
        self.assertEqual(rec["states"]["C"], {"state": "ready", "revision": 1})
        self.assertEqual(self.decide(self.event("Write", file_path="out/free.md")), ({}, None))

    def test_other_events_ignored(self):
        self.assertEqual(self.decide({"hook_event_name": "Stop", "session_id": "s", "cwd": str(self.project)}), ({}, None))


if __name__ == "__main__":
    unittest.main()
