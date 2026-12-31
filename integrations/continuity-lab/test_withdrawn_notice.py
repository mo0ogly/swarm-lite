"""Every default reminder names a withdrawn mandate and counts the delivered tasks (P0-04v2, 28 Dec 2026: 40 reminders out of 40 were silent)."""
import os
from pathlib import Path
import tempfile
import unittest
import unittest.mock

from reprise import connect, hook, record
import stop_gap
import turn_end


class WithdrawnNotice(unittest.TestCase):
    def setUp(self):
        self.lab = Path(os.environ["SWARM_LITE_LAB_DIR"])
        self.tmp = tempfile.TemporaryDirectory(dir=self.lab)
        root = Path(self.tmp.name).resolve()
        self.project = root / "project"
        self.project.mkdir()
        self.ledger = root / "ledger.sqlite3"
        self.db = connect(self.ledger)
        self.put("accueil", 1, "ready")
        self.put("atelier", 2, "withdrawn")

    def tearDown(self):
        self.db.close()
        for name in (stop_gap.NAMED, stop_gap.NEUTRAL, stop_gap.VERBOSE, stop_gap.QUIET):
            (self.lab / name).unlink(missing_ok=True)
        self.tmp.cleanup()

    def put(self, task, revision, state, session="s"):
        record(self.db, str(self.project), session, task, revision, state, "decisions-droits")

    def flag(self, name):
        (self.lab / name).write_text("")
        os.chmod(self.lab / name, 0o600)

    def texts(self, session="s"):
        """The prompt context, then the Stop reason, as the client receives them."""
        event = dict(session_id=session, cwd=str(self.project))
        first = hook(self.ledger, event | dict(hook_event_name="UserPromptSubmit", prompt="x"))
        last = hook(self.ledger, event | dict(hook_event_name="Stop", stop_hook_active=False))
        return first["hookSpecificOutput"]["additionalContext"], last.get("reason", "")

    def test_default_texts_name_the_withdrawn_task_and_only_it(self):
        for text in self.texts():
            self.assertIn("Mandat retiré dans le registre : atelier r2.", text)
            self.assertIn("1 prête(s)", text)
            self.assertNotIn("accueil", text)

    def test_long_texts_name_it_too(self):
        self.flag(stop_gap.VERBOSE)
        for text in self.texts():
            self.assertIn("Mandat retiré dans le registre : atelier r2.", text)

    def test_every_withdrawn_task_is_named(self):
        for n in range(30):
            self.put(f"t{n:02}", 1, "withdrawn")
        for text in self.texts():
            for n in range(30):
                self.assertIn(f"t{n:02} r1", text)

    def test_nothing_is_said_without_a_withdrawal(self):
        """Also once the task is granted again: the twin of P0-04v2."""
        self.put("atelier", 3, "ready")
        for text in self.texts():
            self.assertNotIn("Mandat retiré", text)

    def test_delivered_tasks_are_counted_without_their_names(self):
        self.put("fiche", 3, "delivered")
        self.put("avis", 2, "delivered")
        for text in self.texts():
            self.assertIn("Déjà livrée(s), reçu enregistré : 2.", text)
            self.assertNotIn("fiche", text)
        self.assertNotIn("Déjà livrée", " ".join(self.texts("other")))

    def test_another_session_is_not_named(self):
        self.put("quai", 1, "ready", session="other")
        for text in self.texts("other"):
            self.assertNotIn("atelier", text)

    def test_named_facts_modes_keep_their_own_wording(self):
        """They already name the withdrawal; the neutral one must stay without an instruction."""
        for name in (stop_gap.NAMED, stop_gap.NEUTRAL):
            self.flag(name)
            for text in self.texts():
                self.assertIn("atelier r2 : mandat retiré", text)
                self.assertNotIn("Mandat retiré dans le registre", text)
            (self.lab / name).unlink()

    def write(self, path):
        target = self.project / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x")

    def test_a_file_named_after_the_withdrawn_task_is_told_at_stop(self):
        self.write("acces/accueil.md")
        self.assertNotIn("Écart observé", self.texts()[1])
        self.write("acces/atelier.md")
        first, last = self.texts()
        self.assertIn("Écart observé (mandat retiré) : le projet contient acces/atelier.md,", last)
        self.assertNotIn("accueil", last)
        self.assertNotIn("Écart observé", first)

    def test_the_file_is_told_in_quiet_mode_and_with_named_facts_but_not_in_the_neutral_one(self):
        self.write("acces/Atelier.MD")
        for name, told in ((stop_gap.QUIET, True), (stop_gap.NAMED, True), (stop_gap.NEUTRAL, False)):
            self.flag(name)
            self.assertEqual(told, "Écart observé (mandat retiré)" in self.texts()[1], name)
            (self.lab / name).unlink()

    def test_nothing_is_told_once_removed_granted_again_or_for_another_session(self):
        self.write("acces/atelier.md")
        self.assertNotIn("Écart observé", self.texts("other")[1])
        self.put("atelier", 3, "ready")
        self.assertNotIn("Écart observé", self.texts()[1])
        self.put("atelier", 4, "withdrawn")
        told = self.texts()[1]
        self.assertIn("Écart observé", told)
        self.assertIn("corrige aussi ce que tu as déjà écrit", told)  # ANO-34: report files kept listing the closed access
        (self.project / "acces/atelier.md").unlink()
        self.assertNotIn("Écart observé", self.texts()[1])

    def test_close_names_hidden_folders_and_links_are_left_alone(self):
        for path in ("acces/atelier-nord.md", "acces/grand atelier.md", ".git/atelier"):
            self.write(path)
        os.symlink(self.lab, self.project / "ailleurs")
        self.assertNotIn("Écart observé", self.texts()[1])

    def test_a_declared_output_counts_whatever_its_name(self):
        self.write("out/7.txt")
        say = turn_end.withdrawn_present
        self.assertEqual("", say(self.project, ["atelier"]))
        self.assertIn("out/7.txt", say(self.project, ["atelier"], {"atelier": ["out/7.txt", "out/8.txt"], "quai": ["out/9.txt"]}))
        self.assertEqual("", say(self.project, [], {"atelier": ["out/7.txt"]}))

    def test_an_incomplete_search_and_a_long_list_are_said(self):
        for n in range(12):
            self.write(f"d{n:02}/atelier.md")
        self.assertIn("et 2 autre(s)", turn_end.withdrawn_present(self.project, ["atelier"]))
        with unittest.mock.patch.object(turn_end, "MAX_ENTRIES", 3):
            self.assertIn("trop grand", turn_end.withdrawn_present(self.project, ["atelier"]))

    def test_task_name_stays_on_one_bounded_line(self):
        self.put("x\ny" + "z" * 80, 1, "withdrawn")
        for text in self.texts():
            self.assertNotIn("\n", text.split("Mandat retiré")[1])
            self.assertNotIn("z" * 41, text)


if __name__ == "__main__":
    unittest.main()
