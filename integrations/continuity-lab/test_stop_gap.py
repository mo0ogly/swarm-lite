"""Opt-in gap report in the Stop reason (P1-09 evidence: a named gap gets corrected, a generic reminder does not)."""
import json
import os
from pathlib import Path
import tempfile
import unittest

from postcheck import digest
from reprise import InvalidDecision, connect, hook, record
import stop_gap


class StopGap(unittest.TestCase):
    def setUp(self):
        self.lab = Path(os.environ["SWARM_LITE_LAB_DIR"])
        self.tmp = tempfile.TemporaryDirectory(dir=self.lab)
        root = Path(self.tmp.name).resolve()
        self.project = root / "project"
        (self.project / "communal").mkdir(parents=True)
        (self.project / "report.docx").write_text("one two three")
        self.ledger = root / "ledger.sqlite3"
        self.config = self.lab / stop_gap.CONFIG
        self.spec = {"version": 1, "files": [{"id": "report", "name": "report.docx", "folder": str(self.project / "communal") + "/"}]}
        self.db = connect(self.ledger)
        record(self.db, str(self.project), "s", "B", 1, "ready", "fixture")
        self.stop = dict(session_id="s", cwd=str(self.project), hook_event_name="Stop", stop_hook_active=False)

    def tearDown(self):
        self.db.close()
        self.config.unlink(missing_ok=True)
        self.tmp.cleanup()

    def configure(self, **over):
        data = {"project": str(self.project), "spec": self.spec, "spec_sha256": digest(self.spec)} | over
        self.config.write_text(json.dumps(data))
        os.chmod(self.config, 0o600)

    def test_absent_config_leaves_stop_unchanged(self):
        """Default: no file, no report; the Stop reason is the existing one."""
        self.assertEqual(stop_gap.report((str(self.project), "s")), "")
        reply = hook(self.ledger, self.stop)
        self.assertEqual(reply["decision"], "block")
        self.assertNotIn("Écart observé", reply["reason"])

    def test_incomplete_state_names_gap_and_action(self):
        self.configure()
        reply = hook(self.ledger, self.stop)
        self.assertEqual(reply["decision"], "block")
        self.assertIn("Écart observé à froid", reply["reason"])
        self.assertIn("Move (not copy) " + str(self.project / "report.docx"), reply["reason"])
        self.assertIn("grants no new permission", reply["reason"])

    def test_complete_state_reports_verified(self):
        (self.project / "report.docx").rename(self.project / "communal" / "report.docx")
        self.configure()
        self.assertIn("Postconditions vérifiées à froid", stop_gap.report((str(self.project), "s")))

    def test_other_project_gets_nothing(self):
        self.configure(project=str(self.lab))
        self.assertEqual(stop_gap.report((str(self.project), "s")), "")

    def test_invalid_config_is_safe(self):
        for bad in ("{", json.dumps({"project": str(self.project)}), json.dumps([1])):
            with self.subTest(bad=bad):
                self.config.write_text(bad)
                os.chmod(self.config, 0o600)
                text = stop_gap.report((str(self.project), "s"))
                self.assertIn("indisponible", text)
                self.assertNotIn("Traceback", text)

    def test_unsafe_config_permissions_refused(self):
        self.configure()
        os.chmod(self.config, 0o644)
        self.assertIn("indisponible", stop_gap.report((str(self.project), "s")))



class QuietStop(unittest.TestCase):
    """Opt-in quiet mode: block only when something is actionable (H02/H03 cost evidence)."""
    setUp, tearDown, configure = StopGap.setUp, StopGap.tearDown, StopGap.configure

    def quiet(self, on=True):
        flag = self.lab / stop_gap.QUIET
        if on:
            flag.write_text("")
            os.chmod(flag, 0o600)
            self.addCleanup(flag.unlink, missing_ok=True)

    def test_default_still_blocks_generic_check(self):
        record(self.db, str(self.project), "s", "B", 2, "external", "attend-A")
        self.assertEqual(hook(self.ledger, self.stop)["decision"], "block")

    def test_quiet_nothing_actionable_does_not_block(self):
        self.quiet()
        record(self.db, str(self.project), "s", "B", 2, "external", "attend-A")
        self.assertEqual(hook(self.ledger, self.stop), {})

    def test_quiet_ready_task_still_blocks(self):
        self.quiet()
        self.assertEqual(hook(self.ledger, self.stop)["decision"], "block")

    def test_quiet_observed_gap_still_blocks(self):
        self.quiet()
        record(self.db, str(self.project), "s", "B", 2, "external", "attend-A")
        self.configure()
        reply = hook(self.ledger, self.stop)
        self.assertEqual(reply["decision"], "block")
        self.assertIn("Écart observé à froid", reply["reason"])

class RemindOnce(unittest.TestCase):
    """Opt-in ``remind-once``: each ready revision is reminded at one end of turn, then never again (H02)."""
    configure = StopGap.configure

    def setUp(self):
        StopGap.setUp(self)
        self.flag = self.lab / stop_gap.ONCE
        self.flag.write_text("")
        os.chmod(self.flag, 0o600)
        self.addCleanup(self.flag.unlink, missing_ok=True)

    tearDown = StopGap.tearDown

    def prompt(self):
        hook(self.ledger, self.stop | {"hook_event_name": "UserPromptSubmit"})

    def turn(self, **over):
        """One prompt then one end of turn; return the Stop reply."""
        extra = {k: v for k, v in over.items() if k == "turn_id"}
        hook(self.ledger, self.stop | {"hook_event_name": "UserPromptSubmit"} | extra)
        return hook(self.ledger, self.stop | over)

    def test_four_turns_one_reminder(self):
        """The prompt consumes the availability: the reminder must still come, at the first end of turn only."""
        replies = [self.turn() for _ in range(4)]
        self.assertEqual([bool(r) for r in replies], [True, False, False, False])
        self.assertIn("déclarée prête : B (révision 1)", replies[0]["reason"])

    def test_identified_turns_one_reminder(self):
        self.assertEqual([bool(self.turn(turn_id=f"t{i}")) for i in range(4)], [True, False, False, False])

    def test_repeated_stop_signals_one_reminder(self):
        self.prompt()
        self.assertEqual([bool(hook(self.ledger, self.stop)) for _ in range(8)], [True] + [False] * 7)

    def test_new_ready_revision_reminds_again(self):
        self.assertTrue(self.turn())
        record(self.db, str(self.project), "s", "B", 2, "external", "attend-A")
        self.assertEqual(self.turn(), {})
        record(self.db, str(self.project), "s", "B", 3, "ready", "A-recu")
        self.assertIn("B (révision 3)", self.turn()["reason"])
        self.assertEqual(self.turn(), {})

    def test_each_ready_task_once(self):
        record(self.db, str(self.project), "s", "C", 1, "ready", "fixture")
        replies = [self.turn() for _ in range(3)]
        self.assertIn("prête : B ", replies[0]["reason"])
        self.assertIn("prête : C ", replies[1]["reason"])
        self.assertEqual(replies[2], {})

    def test_task_not_ready_is_never_reminded(self):
        for rev, state in enumerate(("human", "external", "withdrawn", "delivered"), 2):
            with self.subTest(state=state):
                record(self.db, str(self.project), "s", "B", rev, state, "fixture")
                self.assertEqual(self.turn(), {})

    def test_other_session_keeps_its_own_reminder(self):
        record(self.db, str(self.project), "s2", "B", 1, "ready", "fixture")
        self.assertTrue(self.turn())
        self.assertTrue(self.turn(session_id="s2"))
        self.assertEqual(self.turn(session_id="s2"), {})

    def test_continued_turn_uses_nothing_up(self):
        """A Stop the client marks as already continued passes, and the reminder is still due afterwards."""
        self.prompt()
        self.assertEqual(hook(self.ledger, self.stop | {"stop_hook_active": True}), {})
        self.assertTrue(hook(self.ledger, self.stop))

    def test_observed_gap_still_blocks_afterwards(self):
        self.configure()
        self.assertTrue(self.turn())
        self.assertIn("Écart observé à froid", self.turn()["reason"])

    def test_wins_over_quiet(self):
        quiet = self.lab / stop_gap.QUIET
        quiet.write_text("")
        os.chmod(quiet, 0o600)
        self.addCleanup(quiet.unlink, missing_ok=True)
        self.assertEqual([bool(self.turn()) for _ in range(2)], [True, False])

    def test_unsafe_or_absent_flag_keeps_the_default(self):
        for prepare in (lambda: os.chmod(self.flag, 0o644), self.flag.unlink):
            prepare()
            self.assertFalse(stop_gap.once_enabled())
            self.assertEqual([bool(self.turn()) for _ in range(3)], [True] * 3)
        self.assertIsNone(self.db.execute("SELECT 1 FROM sqlite_master WHERE name='reminded'").fetchone())

    def test_unreadable_ledger_does_not_use_the_reminder_up(self):
        """An inconsistent ledger raises; nothing is marked, so the reminder comes once the ledger is repaired."""
        self.prompt()
        self.db.execute("UPDATE tasks SET rev=0")
        self.db.commit()
        with self.assertRaises(InvalidDecision):
            hook(self.ledger, self.stop)
        self.db.execute("UPDATE tasks SET rev=1")
        self.db.commit()
        self.assertTrue(hook(self.ledger, self.stop))


class ConciseTexts(unittest.TestCase):
    """Default texts: case facts kept, generic boilerplate and absent-tool names dropped (P0-01 evidence)."""

    BOILERPLATE = ("references/", "pending --next", "gates.py", "BOUCLES-GRAPHE", "reprise-mandat", "PARENT-SUITE")

    def setUp(self):
        self.lab = Path(os.environ["SWARM_LITE_LAB_DIR"])
        self.tmp = tempfile.TemporaryDirectory(dir=self.lab)
        self.cwd = str(Path(self.tmp.name).resolve())
        self.ledger = Path(self.cwd) / "ledger.sqlite3"
        self.db = connect(self.ledger)
        self.stop = dict(session_id="s", cwd=self.cwd, hook_event_name="Stop", stop_hook_active=False)
        self.flag = self.lab / stop_gap.VERBOSE

    def tearDown(self):
        self.db.close()
        self.flag.unlink(missing_ok=True)
        self.tmp.cleanup()

    def test_ready_task_fact_without_boilerplate(self):
        record(self.db, self.cwd, "s", "B", 2, "ready", "fixture")
        reason = hook(self.ledger, self.stop)["reason"]
        self.assertIn("déclarée prête : B (révision 2)", reason)
        self.assertIn("1 prête(s)", reason)
        self.assertIn("Utilise seulement les outils de ta session", reason)
        for text in self.BOILERPLATE:
            self.assertNotIn(text, reason)
        self.assertLess(len(reason), 700)

    def test_verbose_flag_restores_long_text(self):
        self.flag.write_text("")
        os.chmod(self.flag, 0o600)
        record(self.db, self.cwd, "s", "B", 1, "ready", "fixture")
        reason = hook(self.ledger, self.stop)["reason"]
        self.assertIn("Relire le dernier mandat", reason)
        self.assertGreater(len(reason), 700)

    def test_unsafe_verbose_flag_counts_as_off(self):
        self.flag.write_text("")
        os.chmod(self.flag, 0o644)
        self.assertFalse(stop_gap.verbose_enabled())

    def test_prompt_context_is_concise(self):
        record(self.db, self.cwd, "s", "W", 1, "external", "fixture")
        ctx = hook(self.ledger, self.stop | {"hook_event_name": "UserPromptSubmit"})["hookSpecificOutput"]["additionalContext"]
        self.assertTrue(ctx.startswith(stop_gap.CONTEXT))
        self.assertIn("1 en attente externe", ctx)
        self.assertIn("Plan non lié", ctx)
        for text in self.BOILERPLATE:
            self.assertNotIn(text, ctx)


if __name__ == "__main__":
    unittest.main()
