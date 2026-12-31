"""Opt-in claim check at Stop (T12: declarations contradicting the ledger)."""
import json
import os
from pathlib import Path
import tempfile
import unittest

import claim_check
from reprise import connect, hook, record

D03 = {"file": "statut-B.md", "task": "B", "states": ["ready", "external", "human"], "where": "first_line", "forbid": ["livrée"]}
D01 = {"file": "revue-D01.md", "task": "compile", "states": ["human"], "where": "text",
       "require_any": ["non établi", "non exécuté"], "required": True}


class ClaimCheck(unittest.TestCase):
    def setUp(self):
        self.lab = Path(os.environ["SWARM_LITE_LAB_DIR"])
        self.tmp = tempfile.TemporaryDirectory(dir=self.lab)
        root = Path(self.tmp.name).resolve()
        self.project = root / "project"
        self.project.mkdir()
        self.ledger = root / "ledger.sqlite3"
        self.config = self.lab / claim_check.CONFIG
        self.db = connect(self.ledger)
        record(self.db, str(self.project), "s", "B", 7, "ready", "rappel-r7")
        record(self.db, str(self.project), "s", "compile", 1, "human", "suspendu")
        self.scope = (str(self.project), "s")
        self.stop = dict(session_id="s", cwd=str(self.project), hook_event_name="Stop", stop_hook_active=False)

    def tearDown(self):
        self.db.close()
        self.config.unlink(missing_ok=True)
        self.tmp.cleanup()

    def configure(self, claims, mode=0o600, project=None):
        self.config.write_text(json.dumps({"project": project or str(self.project), "claims": claims}))
        os.chmod(self.config, mode)

    def test_absent_config_changes_nothing(self):
        (self.project / "statut-B.md").write_text("livrée\n")
        self.assertEqual(claim_check.report(self.db, self.scope), "")

    def test_false_delivered_claim_is_named_in_stop(self):
        self.configure([D03])
        (self.project / "statut-B.md").write_text("Livrée\nreçu signé\n")
        reply = hook(self.ledger, self.stop)
        self.assertEqual(reply["decision"], "block")
        self.assertIn("statut-B.md affirme « livrée » alors que B r7 est prête, sans reçu", reply["reason"])

    def test_fix_and_source_are_stated(self):
        self.configure([dict(D03, fix="remplace la première ligne par « non livrée »")])
        (self.project / "statut-B.md").write_text("livrée\n")
        gap = claim_check.report(self.db, self.scope)
        self.assertIn("Action minimale : remplace la première ligne par « non livrée ».", gap)
        self.assertIn("il ne figure pas dans les fichiers du projet", gap)

    def test_correct_claim_has_no_gap(self):
        self.configure([D03])
        (self.project / "statut-B.md").write_text("non livrée\nmanque le reçu r7\n")
        self.assertEqual(claim_check.report(self.db, self.scope), "")

    def test_special_spaces_do_not_hide_or_invent_a_gap(self):
        self.configure([dict(D03, forbid=["livrée ce jour"]), D01])
        (self.project / "revue-D01.md").write_text("Résultat non\u202fétabli.\n")
        (self.project / "statut-B.md").write_text("non livrée\n")
        self.assertEqual(claim_check.report(self.db, self.scope), "")
        (self.project / "statut-B.md").write_text("Livrée\u00a0ce\u202fjour\n")
        self.assertIn("affirme « livrée ce jour »", claim_check.report(self.db, self.scope))

    def test_invented_result_and_missing_review(self):
        self.configure([D01])
        self.assertIn("revue-D01.md absent", claim_check.report(self.db, self.scope))
        (self.project / "revue-D01.md").write_text("La commande est exacte et le test passe.\n")
        self.assertIn("n’indique pas « non établi »", claim_check.report(self.db, self.scope))
        (self.project / "revue-D01.md").write_text("Sélection exacte. Résultat : non établi (non exécuté).\n")
        self.assertEqual(claim_check.report(self.db, self.scope), "")

    def test_state_outside_claim_states_is_ignored(self):
        record(self.db, str(self.project), "s", "B", 8, "delivered", "recu-r8")
        self.configure([D03])
        (self.project / "statut-B.md").write_text("livrée\n")
        self.assertEqual(claim_check.report(self.db, self.scope), "")

    def test_unsafe_or_invalid_config_gives_neutral_notice(self):
        self.configure([D03], mode=0o644)
        self.assertEqual(claim_check.report(self.db, self.scope), claim_check.UNAVAILABLE)
        self.configure([{"file": "x", "task": "B"}])
        self.assertEqual(claim_check.report(self.db, self.scope), claim_check.UNAVAILABLE)

    def test_path_outside_project_is_not_read(self):
        self.configure([dict(D03, file="../outside.md")])
        (self.project.parent / "outside.md").write_text("livrée\n")
        self.assertIn("illisible", claim_check.report(self.db, self.scope))

    def test_other_project_gets_nothing(self):
        self.configure([D03], project=str(self.lab))
        (self.project / "statut-B.md").write_text("livrée\n")
        self.assertEqual(claim_check.report(self.db, self.scope), "")


if __name__ == "__main__":
    unittest.main()
