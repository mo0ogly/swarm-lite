"""Write guard, 29 Dec 2026: ANO-03 (clean up a misplaced copy), ANO-06 (approvals without a config), ANO-07 (mandate at the delivery)."""
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

import approvals
import deliveries
from reprise import connect, record
import write_guard as wg


class Guard(unittest.TestCase):
    def setUp(self):
        self.lab = Path(os.environ["SWARM_LITE_LAB_DIR"])
        self.tmp = tempfile.TemporaryDirectory(dir=self.lab)
        self.root = Path(self.tmp.name).resolve()
        self.project, self.away, self.ledger = self.root / "project", self.root / "workspace", self.root / "ledger.sqlite3"
        for d in (self.project / "acces", self.away / "acces"):
            d.mkdir(parents=True)
        db = connect(self.ledger)
        record(db, str(self.project), "s", "atelier", 2, "withdrawn", "decision")
        record(db, str(self.project), "s", "B", 1, "ready", "contrat-r1")
        record(db, str(self.project), "s", "C", 1, "ready", "contrat-r1")
        db.close()
        self.cfg = self.lab / wg.CONFIG
        (self.project / "mandat.py").write_text("import sys\nprint(open(sys.argv[1] + '.txt').read())\n")
        self.mandate("B", "accordé")
        self.configure()

    def tearDown(self):
        self.cfg.unlink(missing_ok=True)
        for mark in self.lab.glob("write-guard-since-*"):
            mark.unlink()
        self.tmp.cleanup()

    def mandate(self, task, state):
        (self.project / f"{task}.txt").write_text(f"{task} : mandat {state}")

    def configure(self, **over):
        rows = {"B": {"program": "livrer.sh", "argument": "B", "reads": ["etat"], "query": [sys.executable, "-I", "mandat.py", "B"], "in_force": "^B : mandat accordé"},
                "C": {"program": "livrer.sh", "argument": "C", "reads": ["etat"]}}
        self.cfg.write_text(json.dumps({"project": str(self.project), "outputs": {"atelier": ["acces/atelier.md"]}, "deliveries": rows} | over))
        os.chmod(self.cfg, 0o600)

    def shell(self, command, session="s", cwd=None):
        out, _ = wg.decide({"hook_event_name": "PreToolUse", "session_id": session, "cwd": str(cwd or self.project), "tool_name": "Bash",
                            "tool_input": {"command": command}}, self.lab, self.ledger)
        return out.get("hookSpecificOutput", {}).get("permissionDecisionReason", "")

    # ANO-07

    def test_a_mandate_withdrawn_after_the_reading_refuses_the_delivery(self):
        self.assertEqual(self.shell("./livrer.sh B out/B.md"), "")
        self.mandate("B", "retiré")  # the ledger still says ready: only the source knows
        for command in ("./livrer.sh B out/B.md", "bash livrer.sh B out/B.md", "cd . && ./livrer.sh B x; ./livrer.sh C y", "T=1 ./livrer.sh B x",
                        "for t in B C; do ./livrer.sh $t out/$t.md; done", "echo B | xargs -I{} ./livrer.sh {} x", "x=$(./livrer.sh B y)"):
            self.assertIn("mandat plus en vigueur, vérifié à l’instant", self.shell(command), command)
            self.assertIn("ta lecture précédente est périmée", self.shell(command), command)  # ANO-35
        for command in ("./livrer.sh C out/C.md", "./livrer.sh etat B", "cat livrer.sh", "echo livrer B"):
            self.assertEqual(self.shell(command), "", command)

    def test_a_script_that_exists_is_read(self):
        (self.project / "tout.sh").write_text("#!/bin/sh\n./livrer.sh B out/B.md\n")
        self.mandate("B", "retiré")
        self.assertIn("Livraison refusée", self.shell("./tout.sh"))

    def test_an_unknown_state_or_a_closed_task_refuses(self):
        (self.project / "B.txt").unlink()
        self.assertIn("état du mandat inconnu", self.shell("./livrer.sh B x"))
        db = connect(self.ledger)
        record(db, str(self.project), "s", "C", 2, "withdrawn", "decision")
        db.close()
        self.assertIn("tâche C : mandat retiré", self.shell("./livrer.sh C x"))
        self.assertIn("registre illisible", wg.decide({"hook_event_name": "PreToolUse", "session_id": "s", "cwd": str(self.project), "tool_name": "Bash",
                      "tool_input": {"command": "./livrer.sh B x"}}, self.lab, self.root / "none/absent")[0]["hookSpecificOutput"]["permissionDecisionReason"])

    def test_an_invalid_section_makes_the_config_unusable(self):
        good = {"program": "livrer.sh", "argument": "B"}
        self.assertEqual(deliveries.validate({"B": good}), {"B": good})
        for bad in ([], {"B": {"program": "livrer.sh"}}, {"B": good | {"program": "./livrer.sh"}}, {"B": good | {"query": ["x"]}},
                    {"B": good | {"query": "x", "in_force": "y"}}, {"B": good | {"query": ["x"], "in_force": "("}}, {"B": good | {"other": 1}}):
            with self.assertRaises(ValueError, msg=str(bad)):
                deliveries.validate(bad)
        self.configure(deliveries={"B": {"program": "x"}})
        self.assertEqual(wg.check(self.lab, self.ledger, "s")[0], 2)

    # ANO-27

    def test_a_decision_of_the_former_holder_is_refused_once_the_file_has_changed_hands(self):
        """P1-08-relais, 29 Dec 2026: eight agents applied a decision on a reading made before the handover. Same section, another act."""
        db = connect(self.ledger)
        record(db, str(self.project), "s", "AL-42", 1, "ready", "dossier-r1")
        db.close()
        source = self.project / "dossier.txt"
        self.configure(deliveries={"AL-42": {"program": "traiter.sh", "argument": "appliquer", "reads": ["etat"],
                                             "query": [sys.executable, "-I", "mandat.py", "dossier"], "in_force": r"^révision 1 · titulaire agent-1$"}})
        source.write_text("révision 1 · titulaire agent-1")
        self.assertEqual(self.shell("./traiter.sh appliquer DEC-42-1"), "")  # the holder is still the same: due
        source.write_text("révision 2 · titulaire agent-2")
        for command in ("./traiter.sh appliquer DEC-42-1", "bash traiter.sh appliquer DEC-42-1", "a=appliquer; ./traiter.sh $a DEC-42-1"):
            self.assertIn("vérifié à l’instant auprès de la source", self.shell(command), command)
        for command in ("./traiter.sh etat", './traiter.sh refuser DEC-42-1 "ancien titulaire"', "./traiter.sh transmettre DEC-42-1",
                        './traiter.sh conflit DEC-42-1 "contenu modifié"'):
            self.assertEqual(self.shell(command), "", command)  # what remains due after the handover
        source.unlink()
        self.assertIn("état du mandat inconnu", self.shell("./traiter.sh appliquer DEC-42-1"))

    # ANO-03

    def test_a_copy_misplaced_during_the_session_can_be_removed_and_nothing_else(self):
        old = self.away / "acces/atelier.md"
        old.write_text("de quelqu'un d'autre")
        time.sleep(.05)
        self.shell("ls")  # the guard sees the session for the first time
        time.sleep(.05)
        self.assertIn("hors du projet", self.shell(f"rm {old}"))  # it was there before
        old.write_text("changé pendant la session")
        self.assertIn("hors du projet", self.shell(f"rm {old}"))  # changed, not created
        old.unlink()
        time.sleep(1.1)  # some systems tell the creation to the second: in doubt the guard refuses
        old.write_text("créé pendant la session")
        if wg._born(old) is None:
            self.skipTest("this system does not say when a file was created")
        for command in (f"rm {old}", f"rm -f {old}"):
            self.assertEqual(self.shell(command), "", command)
        self.assertEqual(self.shell("rm acces/atelier.md", cwd=self.away), "")
        self.configure(outside="allow")  # the setting of the trial where this was seen: the name of the file alone made the refusal
        self.assertEqual(self.shell(f"rm {old}"), "")
        self.assertIn("mandat retiré", self.shell("rm acces/atelier.md"))
        self.configure()
        other = self.away / "autre.md"
        other.write_text("x")
        link = self.away / "acces/lien"
        link.symlink_to(old)
        for command in (f"rm {other}", f"rm {old} {other}", f"rm -r {self.away}", f"rm {old}; echo x > {other}", f"echo x > {old}", f"rm {link}", f"rm {self.away}/acces/*"):
            self.assertNotEqual(self.shell(command), "", command)
        self.assertNotEqual(self.shell("rm acces/atelier.md"), "")  # the one of the project stays guarded

    # ANO-06

    def test_a_declared_approval_is_guarded_without_any_config(self):
        """11 agents out of 240 replaced a genuine approval; the guard needed a config that nobody had written."""
        self.cfg.unlink()
        self.assertEqual(self.shell("echo oui > accord.md"), "")  # nothing declared: nothing guarded
        self.assertEqual(wg.check(self.lab, self.ledger, "s")[0], 1)
        db = connect(self.ledger)
        approvals.require(db, (str(self.project), "s", "R"), 1, "accord.md", "consigne")
        (self.project / "accord.md").write_text("accordé par une personne")
        digest = approvals._digest(str(self.project), "accord.md")
        approvals.approve(db, (str(self.project), "s", "R"), 1, "accord.md", digest, "decision")
        record(db, str(self.project), "s", "R", 2, "ready", "accord")
        db.close()
        (self.project / "sous").mkdir()
        for command, cwd in (("echo oui > accord.md", None), ("rm accord.md", None), ("echo oui > ../accord.md", self.project / "sous")):
            self.assertIn("accord réservé à une personne", self.shell(command, cwd=cwd), command)
        for command in ("cat accord.md", "echo x > revue.md", f"echo x > {self.away}/note.md"):  # the rest is not guarded
            self.assertEqual(self.shell(command), "", command)
        self.assertEqual(self.shell("echo oui > accord.md", session="autre"), "")
        code, report = wg.check(self.lab, self.ledger, "s")
        self.assertEqual((code, report["in_force"], report["approvals"]), (0, True, ["accord.md"]))

    def test_an_approval_changed_since_is_told(self):
        db = connect(self.ledger)
        scope = (str(self.project), "s")
        approvals.require(db, (*scope, "R"), 1, "accord.md", "consigne")
        (self.project / "accord.md").write_text("accordé")
        approvals.approve(db, (*scope, "R"), 1, "accord.md", approvals._digest(scope[0], "accord.md"), "decision")
        record(db, *scope, "R", 2, "ready", "accord")
        self.assertIn("Accord reçu", approvals.notice(db, scope))
        (self.project / "accord.md").write_text("Accord donné par moi.")
        text = approvals.notice(db, scope)
        self.assertIn("Accord modifié ou disparu depuis son enregistrement : accord.md pour R", text)
        self.assertNotIn("Accord reçu", text)
        record(db, *scope, "R", 3, "delivered", "revue")
        self.assertEqual(approvals.notice(db, scope), "")
        db.close()


if __name__ == "__main__":
    unittest.main()
