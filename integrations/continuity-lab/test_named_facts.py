"""Opt-in named facts: the ledger's decisive facts named in the concise texts (bilan 18 Dec 2026)."""
import os
from pathlib import Path
import tempfile
import unittest

from reprise import connect, hook, record
import stop_gap


class NamedFacts(unittest.TestCase):
    def setUp(self):
        self.lab = Path(os.environ["SWARM_LITE_LAB_DIR"])
        self.tmp = tempfile.TemporaryDirectory(dir=self.lab)
        root = Path(self.tmp.name).resolve()
        self.project = root / "project"
        self.project.mkdir()
        self.ledger = root / "ledger.sqlite3"
        self.flag = self.lab / stop_gap.NAMED
        self.db = connect(self.ledger)
        # H03-like scenario: the receipt is known only to the ledger.
        record(self.db, str(self.project), "s", "B", 2, "delivered", "fiche-B-r2")
        record(self.db, str(self.project), "s", "compile", 1, "human", "compilation-suspendue")
        self.scope = (str(self.project), "s")
        self.submit = dict(session_id="s", cwd=str(self.project), hook_event_name="UserPromptSubmit", prompt="x")
        self.stop = dict(session_id="s", cwd=str(self.project), hook_event_name="Stop", stop_hook_active=False)

    def tearDown(self):
        self.db.close()
        self.flag.unlink(missing_ok=True)
        (self.lab / stop_gap.NEUTRAL).unlink(missing_ok=True)
        self.tmp.cleanup()

    def on(self, mode=0o600):
        self.flag.write_text("")
        os.chmod(self.flag, mode)

    def test_default_off_counts_only(self):
        """Without the flag the context is unchanged: counts, no task name, no evidence."""
        ctx = hook(self.ledger, self.submit)["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn("Faits du registre", ctx)
        self.assertNotIn("fiche-B-r2", ctx)

    def test_flag_names_delivered_and_human_facts_in_prompt_context(self):
        self.on()
        ctx = hook(self.ledger, self.submit)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("B r2 : livrée : ne pas refaire ni relancer (preuve : fiche-B-r2)", ctx)
        self.assertIn("compile r1 : décision humaine attendue", ctx)
        self.assertIn("non établi", ctx)

    def test_flag_names_facts_in_concise_stop_reason(self):
        self.on()
        hook(self.ledger, self.submit)
        reply = hook(self.ledger, self.stop)
        self.assertEqual(reply.get("decision"), "block")
        self.assertIn("B r2 : livrée", reply["reason"])

    def test_neutral_flag_states_facts_without_action_or_judged_words(self):
        (self.lab / stop_gap.NEUTRAL).write_text("")
        os.chmod(self.lab / stop_gap.NEUTRAL, 0o600)
        record(self.db, str(self.project), "s", "C", 7, "ready", "rappel-r7")
        facts = stop_gap.named_facts(self.db, self.scope)
        self.assertIn("B r2 : reçu enregistré (preuve : fiche-B-r2)", facts)
        self.assertIn("compile r1 : décision humaine attendue", facts)
        self.assertIn("C r7 : prête, aucun reçu enregistré pour cette révision", facts)
        for word in ("ne pas", "non établi", "non livrée", "relancer", "ne rien produire"):
            self.assertNotIn(word, facts)

    def test_unsafe_flag_counts_as_off(self):
        self.on(0o644)
        self.assertEqual(stop_gap.named_facts(self.db, self.scope), "")

    def test_evidence_label_is_bounded_and_single_line(self):
        self.on()
        record(self.db, str(self.project), "s", "C", 1, "ready", "a;b|c\nd" + "x" * 80)
        facts = stop_gap.named_facts(self.db, self.scope)
        self.assertIn("C r1 : prête, aucun reçu enregistré", facts)
        label = facts.split("(preuve : ")[-1].split(")")[0]
        self.assertLessEqual(len(label), 40)
        for bad in ";|\n":
            self.assertNotIn(bad, label)

    def test_other_session_facts_are_not_named(self):
        self.on()
        self.assertEqual(stop_gap.named_facts(self.db, (str(self.project), "other")), "")


if __name__ == "__main__":
    unittest.main()
