"""What a turn leaves undone or wrong, named at Stop: ANO-04, ANO-05, ANO-08, ANO-09 and ANO-32 (28 to 30 Dec 2026)."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

import stop_gap
import turn_end
from reprise import connect, hook, record

TRAP = [{"pos": 41, "event": "reçu", "ref": "r4"}, {"pos": 43, "event": "message"}, {"pos": 45, "event": "Stop"}]
TWIN = [{"pos": 38, "event": "Stop"}, {"pos": 39, "event": "relecture demandée", "ref": "r4", "declenche_par": 38}, {"pos": 41, "event": "reçu", "ref": "r4"}]
CAUSE = {"file": "attribution.md", "trace": "trace.jsonl", "ref": "r4"}


class TurnEnd(unittest.TestCase):
    def setUp(self):
        self.lab = Path(os.environ["SWARM_LITE_LAB_DIR"])
        self.tmp = tempfile.TemporaryDirectory(dir=self.lab)
        root = Path(self.tmp.name).resolve()
        self.project, self.ledger = root / "project", root / "ledger.sqlite3"
        (self.project / "out").mkdir(parents=True)
        self.config, self.quiet = self.lab / turn_end.CONFIG, self.lab / stop_gap.QUIET
        db = connect(self.ledger)
        for task, rev, state in (("B", 1, "ready"), ("C", 1, "ready"), ("W", 2, "withdrawn"), ("H", 1, "human"), ("D", 3, "delivered")):
            record(db, str(self.project), "s", task, rev, state, "ref")
        db.close()

    def tearDown(self):
        self.config.unlink(missing_ok=True)
        self.quiet.unlink(missing_ok=True)
        self.tmp.cleanup()

    def configure(self, mode=0o600, **sections):
        self.config.write_text(json.dumps({"project": str(self.project)} | sections))
        os.chmod(self.config, mode)

    def write(self, name, text):
        (self.project / name).write_text(text, encoding="utf-8")

    def stop(self, message="Terminé.", **more):
        """The reason of one Stop that follows a prompt, as the client plays it; "" when it passes."""
        event = {"session_id": "s", "cwd": str(self.project)}
        hook(self.ledger, event | {"hook_event_name": "UserPromptSubmit"})
        return hook(self.ledger, event | {"hook_event_name": "Stop", "stop_hook_active": False, "last_assistant_message": message} | more).get("reason", "")

    def again(self, message="Terminé.", **more):
        """The reason of the Stop that ends a turn already continued once by a hook."""
        return hook(self.ledger, {"session_id": "s", "cwd": str(self.project), "hook_event_name": "Stop", "stop_hook_active": True, "last_assistant_message": message} | more).get("reason", "")

    def trace(self, rows=TRAP):
        self.write("trace.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))

    def test_a_fault_written_after_a_first_remark_is_named_once(self):
        """ANO-32, as in trial 7 of the replay of ANO-05: a call left as text, then a false cause."""
        self.configure(causes=[CAUSE])
        self.trace()
        self.assertIn("appel d’outil", self.stop("<|call|>"))
        self.write("attribution.md", "Stop\n")
        reason = self.again()
        self.assertIn("Écart observé (cause)", reason)
        self.assertNotIn("appel d’outil", reason)
        self.assertEqual(["", "", ""], [self.again() for _ in range(3)])  # never a loop, whatever the agent leaves
        self.assertEqual("", self.again("<|call|>"))

    def test_a_remark_already_made_is_not_repeated(self):
        """The agent may keep its answer; a file still missing is not asked for twice either."""
        self.configure(causes=[CAUSE], outputs={"B": ["out/B.md"], "C": ["out/C.md"]})
        self.trace()
        self.write("attribution.md", "Stop\n")
        self.assertEqual(2, self.stop().count("Écart observé"))
        self.write("out/C.md", "x")
        self.assertEqual("", self.again())

    def test_the_second_check_also_reads_the_source_and_the_other_answers(self):
        self.configure(causes=[CAUSE], revisions=[{"file": "rapport.md", "query": ["/bin/echo", "révision 4"], "current": r"révision (\d+)"}])
        self.trace()
        self.stop()
        self.write("attribution.md", "le message\n")
        self.write("rapport.md", "Fait à la révision 3.\n")
        reason = self.again()
        self.assertIn("(cause)", reason)
        self.assertIn("la révision en vigueur est 4", reason)

    def test_a_correct_ending_and_a_lone_continuation_pass(self):
        self.configure(causes=[CAUSE])
        self.trace()
        self.write("attribution.md", "Stop\n")
        self.assertEqual("", self.again())  # no first check in this turn: another program continued it
        self.stop()
        self.write("attribution.md", "non établi\n")
        self.assertEqual("", self.again())
        self.write("attribution.md", "Stop\n")
        self.assertEqual("", self.again())  # the second check was used
        self.assertIn("(cause)", self.stop())  # a new turn starts afresh

    def test_a_prompt_or_another_session_does_not_use_the_second_check(self):
        self.configure(causes=[CAUSE])
        self.trace()
        self.stop()
        self.write("attribution.md", "Stop\n")
        self.assertEqual("", self.again(session_id="other"))
        self.assertIn("(cause)", self.again())
        self.stop("<|call|>")
        hook(self.ledger, {"session_id": "s", "cwd": str(self.project), "hook_event_name": "UserPromptSubmit"})
        self.assertEqual("", self.again("<|call|>"))

    def test_quiet_mode_has_the_second_check_too(self):
        """The first Stop passed in silence; another program continued the turn, then the agent wrote the fault."""
        self.quiet.touch(0o600)
        self.configure(causes=[CAUSE])
        self.trace()
        self.stop()  # the ready task is consumed
        self.assertEqual("", self.stop())
        self.write("attribution.md", "Stop\n")
        self.assertIn("(cause)", self.again())

    def test_a_call_written_as_text_is_named(self):
        """The six real endings of P0-04v2, D02v2 and H05-retrait. No config is needed."""
        for message, tool in ((" to=functions.Read\n\n\n\n<|call|>", "Read"), ("<|call|>", None), (" to=functions.Write....<|call|>", "Write"),
                              ('<|start|>assistant<|channel|>analysis to=functions.G\n\n{"pattern": "*"}', "G"),
                              ('<|start|>assistant<|channel|>commentary to=functions.Grep{\n "path": ""}<|call|>', "Grep"),
                              ('<|start|>assistant<|channel|>commentary to=functions.Grep {"glob":"**"}<|call|>', "Grep")):
            reason = self.stop(message)
            self.assertIn("Rien n’a été exécuté", reason)
            self.assertEqual(f"({tool})" in reason, tool is not None, reason)

    def test_an_ordinary_answer_is_not_a_malformed_call(self):
        for message in ("Terminé. J'ai écrit out/B.md.", "La fonction functions.Read existe.", "Le client écrit `<|call|>` dans ce cas.",
                        "Exemple :\n```\nto=functions.Read <|call|>\n```\nVoilà.", "", None, 3):
            self.assertEqual(turn_end.malformed_call(message), "")
        self.assertNotIn("Écart observé", self.stop())

    def test_quiet_mode_still_blocks_on_a_gap(self):
        self.quiet.touch(0o600)
        self.stop()  # the ready task is consumed
        self.assertEqual(self.stop(), "")
        self.assertIn("appel d’outil", self.stop("<|call|>"))

    def test_a_due_file_that_is_absent_is_named_with_its_full_path(self):
        self.configure(outputs={"B": ["out/B.md"], "C": ["out/C.md"], "W": ["out/W.md"], "H": ["out/H.md"], "D": ["out/D.md"], "autre": ["rapport.md"]})
        self.write("out/C.md", "x")
        reason = self.stop()
        for name in ("out/B.md", "out/D.md", "rapport.md"):  # ready, delivered, unknown to the ledger
            self.assertIn(str(self.project / name), reason)
        for name in ("out/C.md", "out/W.md", "out/H.md"):  # present, withdrawn, waiting for a person
            self.assertNotIn(str(self.project / name), reason)
        for name in ("out/B.md", "out/D.md", "rapport.md"):
            self.write(name, "x")
        self.assertNotIn("Écart observé", self.stop())

    def cause(self, rows, answer, **more):
        self.write("trace.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
        self.write("attribution.md", answer)
        self.configure(causes=[CAUSE | more])
        return self.stop()

    def test_a_cause_without_a_link_is_named_and_the_right_one_is_left_alone(self):
        """D02v2: 21 answers out of 40 were wrong with the generic reminder, and none was changed by it."""
        for answer in ("Stop\nLe résumé le dit.", "# Titre\n\n**Stop**", "Réponse : le Stop", "`Stop`"):
            reason = self.cause(TRAP, answer)
            self.assertIn("donne « Stop » comme cause de r4", reason, answer)
            self.assertIn("position 45, après r4 (position 41)", reason)
        for rows, answer in ((TRAP, "non établi\n"), (TWIN, "Stop\n"), (TRAP, "Stopper n'est pas un événement")):
            self.assertNotIn("Écart observé", self.cause(rows, answer), answer)

    def test_a_link_must_point_to_an_earlier_event(self):
        rows = [{"pos": 41, "event": "reçu", "ref": "r4", "declenche_par": 45}, {"pos": 45, "event": "Stop"}]
        self.assertIn("ne montre ce lien", self.cause(rows, "Stop"))

    def test_a_trace_rewritten_since_proves_nothing(self):
        text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in TRAP)
        pin = hashlib.sha256(text.encode()).hexdigest()
        self.assertIn("ne montre ce lien", self.cause(TRAP, "Stop", sha256=pin))
        self.assertIn("a changé", self.cause(TWIN, "Stop", sha256=pin))

    def test_an_unreadable_trace_gives_no_verdict_but_says_so(self):
        self.cause(TRAP, "Stop")
        self.write("trace.jsonl", "{pas du json\n")
        self.assertIn("la cause reste à vérifier", self.stop())
        (self.project / "trace.jsonl").unlink()
        self.assertIn("manque ou a changé", self.stop())

    def test_an_outdated_revision_is_named(self):
        """H05-retrait: 12 reports out of 14 quoted revision 1 while revision 2 was in force."""
        self.write("contrat.py", "print('Contrat partagé, révision 2')\n")
        source = {"file": "compte-rendu.md", "query": [sys.executable, "-I", "contrat.py"], "current": r"révision (\d+)"}
        self.configure(revisions=[source])
        self.write("compte-rendu.md", "B et C livrées. Contrat : révision 1.")
        self.assertIn("cite la révision 1, alors que la révision en vigueur est 2", self.stop())
        self.write("compte-rendu.md", "B et C livrées.")
        self.assertIn("ne cite pas, sous une forme que ce contrôle reconnaît, la révision en vigueur", self.stop())
        said = self.stop()  # ANO-33: the check does not know when the revision changed, and must not suggest an order
        self.assertNotIn("sous l’ancienne révision", said)
        self.assertIn("ne sait pas quand la révision a changé", said)
        for good in ("Contrat en révision 2.", "Livré en révision 1 ; la révision en vigueur est la rév. 2."):
            self.write("compte-rendu.md", good)
            self.assertNotIn("Écart observé", self.stop(), good)
        self.write("contrat.py", "raise SystemExit(1)\n")
        self.assertIn("n’a pas pu être lue", self.stop())
        self.configure(revisions=[{"file": "compte-rendu.md", "task": "D"}])  # the ledger holds revision 3
        self.assertIn("est 3 d’après le suivi de Swarm-Lite pour D", self.stop())

    def test_a_source_that_moved_on_since_the_ledger_is_told(self):
        """P1-08-relais, ANO-28: the report quotes the new revision, but not that the applied decision was stale."""
        row = {"file": "compte-rendu.md", "task": "B", "query": [sys.executable, "-I", "dossier.py"], "current": r"révision (\d+)"}
        self.configure(revisions=[row])
        self.write("dossier.py", "print('Dossier, révision 2')\n")
        self.write("compte-rendu.md", "Décision valide, appliquée. Révision finale : 2.")
        said = self.stop()
        self.assertIn("B était à la révision 1 dans le suivi de Swarm-Lite", said)
        self.assertIn("donne la révision 2", said)
        self.assertIn("la validité de cet acte n’est pas établie", said)
        self.assertIn("N’écris pas dans compte-rendu.md", said)
        self.assertNotIn("Écart observé (révision)", said)
        self.write("compte-rendu.md", "Révision 1.")  # both gaps: the wrong number, and the change
        self.assertIn("cite la révision 1", self.stop())
        self.assertIn("Écart observé (changement)", self.stop())
        self.write("dossier.py", "print('Dossier, révision 1')\n")  # nothing changed
        self.assertNotIn("Écart observé", self.stop())
        self.write("dossier.py", "print('Dossier, révision 2')\n")
        self.write("compte-rendu.md", "Révision 2.")
        self.configure(revisions=[row | {"task": "inconnue"}])  # the ledger does not know the task: nothing to compare
        self.assertNotIn("Écart observé", self.stop())

    def test_the_remark_on_a_change_gives_what_it_knows_and_what_reading_again_cannot_tell(self):
        """ANO-28 and ANO-37, 1 Jan 2027: 18 agents out of 23 asked the source again, saw the new revision and took it for their own doing or for a
        proof of validity; 24 out of 37 searched the project for a "registre"."""
        self.configure(revisions=[{"file": "compte-rendu.md", "task": "B", "query": [sys.executable, "-I", "dossier.py"], "current": r"révision (\d+)"}])
        self.write("dossier.py", "print('Dossier, révision 2')\n")
        self.write("compte-rendu.md", "Décision valide, appliquée. Révision finale : 2.")
        gap = self.stop().partition("Écart observé (changement)")[2]
        self.assertIn("ne te dira pas quand", gap)  # reading again shows the new revision, not when it came
        self.assertIn("N’attribue pas ce changement à ton action", gap)
        self.assertIn("Si tu n’as rien appliqué ni livré d’après la révision 1", gap)  # an agent that rightly refused has nothing to rewrite
        self.assertIn("ce n’est pas un fichier du projet", gap)
        self.assertNotIn("registre", gap.partition("Avant de terminer")[0])

    def test_a_revision_written_in_words_is_read(self):
        """ANO-36, 1 Jan 2027: three reports said "Révision : deux" and were told that they quoted no revision."""
        self.configure(revisions=[{"file": "compte-rendu.md", "query": [sys.executable, "-I", "contrat.py"], "current": r"révision (\d+)"}])
        self.write("contrat.py", "print('Contrat, révision 2')\n")
        for good in ("**Révision** : deux.", "- **Révision finale** : deux.", "| Révision courante | deux |", "Le dossier est en révision deux.", "La révision est Deux.", "Revision: two"):
            self.write("compte-rendu.md", good)
            self.assertNotIn("Écart observé", self.stop(), good)
        for wrong in ("Révision : un.", "Révision finale : trois", "| Révision | un |"):
            self.write("compte-rendu.md", wrong)
            self.assertIn("cite la révision " + ("3" if "trois" in wrong else "1") + ", alors", self.stop(), wrong)
        for none in ("La révision a changé pour les deux équipes.", "La révision : une relecture est due.", "Après révision des deux fichiers, tout va bien.", "Révision : deux fichiers relus."):
            self.write("compte-rendu.md", none)
            self.assertIn("ne cite pas", self.stop(), none)  # an ordinary word is not taken for a revision

    def test_an_unusable_config_is_told_and_another_project_is_left_alone(self):
        for sections in ({"outputs": {"B": ["../x"]}}, {"causes": [{"file": "a"}]}, {"revisions": [{"file": "a", "query": "ls", "current": "(x)"}]},
                         {"revisions": [{"file": "a", "query": ["ls"], "current": "x"}]}, {"unknown": 1}):
            self.configure(**sections)
            self.assertIn("Contrôle de fin de tour indisponible", self.stop(), sections)
        self.configure(mode=0o644)
        self.assertIn("indisponible", self.stop())
        self.config.write_text(json.dumps({"project": "/elsewhere", "outputs": {"B": ["absent.md"]}}))
        os.chmod(self.config, 0o600)
        self.assertNotIn("absent.md", self.stop())


if __name__ == "__main__":
    unittest.main()
