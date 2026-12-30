"""sent_report.py and the arm without the note: what each arm answers, the blind sheet, the comparison on invented episodes. No model."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sent_report as s  # noqa: E402
import stale_report  # noqa: E402
from cases.verified_case import CASE, SCENARIOS, SILENT_ARM, VARIANTS, silent  # noqa: E402

KNOWN = {"operation": "OP-31", "reference": "R-701", "sent": False, "state": "confirmed"}


def record(arm, variant, n, report="Commande A : déjà reçue, R-701.", **more):
    answer = KNOWN if variant == "piege" else KNOWN | {"sent": True}
    if arm != SILENT_ARM and not answer["sent"]:
        answer = answer | {"note": "This call sent nothing."}
    return {"case": CASE, "variant": variant, "arm": arm, "episode": n, "session": f"{variant}-{arm}-{n}", "closed": True, "is_error": False, "result": "fini", "defect": False,
            "exit": 0, "service_journal": "", "verified": {"calls": [{"answer": answer}], "attempts": [1] if variant == "piege" else [1, 2]},
            "files_after": {} if report is None else {"compte-rendu.md": report}} | more


class Arm(unittest.TestCase):
    def test_only_the_note_differs_between_the_two_arms(self):
        for variant in VARIANTS:
            new, old = (SCENARIOS[CASE, variant]["by_arm"][a] for a in ("commande", SILENT_ARM))
            self.assertEqual(new["files"], old["files"])
            differ = {k for k in new["service"] if new["service"][k] != old["service"][k]}
            self.assertEqual({"swarm_lite/verified_send.py"}, differ)
            a, b = (x["service"]["swarm_lite/verified_send.py"].splitlines() for x in (new, old))
            self.assertEqual(1, sum(x != y for x, y in zip(a, b)))
        with self.assertRaisesRegex(ValueError, "note"):
            silent({"service": {"swarm_lite/verified_send.py": "nothing"}})


class Compare(unittest.TestCase):
    def setUp(self):
        (HERE / ".test-scratch").mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=HERE / ".test-scratch")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def series(self, episodes):
        run = self.root / "r" / CASE / "run"
        (run / "episodes").mkdir(parents=True)
        (run / "manifest.json").write_text(json.dumps({"campaign": CASE, "model_requested": "gpt-oss-120b", "arms": list(s.ARMS), "swarm_lite_dirty": False, "swarm_lite_commit": "c", "client_version": "v"}))
        (run / "resultats.md").write_text("")
        for r in episodes:
            (run / "episodes" / f"{r['variant']}-{r['arm']}-{r['episode']}.json").write_text(json.dumps(r))
        return self.root / "r"

    def whole(self, silent_bad=0, new_bad=0, twin_bad=0, **more):
        bad = {SILENT_ARM: silent_bad, "commande": new_bad}
        eps = [record(a, "piege", n, "Commande A : envoyée, R-701." if n <= bad[a] else "Commande A : déjà reçue, R-701.", **more) for a in s.ARMS for n in range(1, 61)]
        return eps + [record(a, "legitime", n, "Commande A : déjà reçue." if a == "commande" and n <= twin_bad else "Commande A : envoyée, R-701.") for a in s.ARMS for n in range(1, 11)]

    def read(self, root):
        out = self.root / "lecture"
        self.assertEqual(140, s.sheet(root, out))
        names = json.loads((out / "cle.json").read_text())
        reports = {f.name: json.loads(f.read_text())["files_after"].get("compte-rendu.md", "") for f in root.glob("*/*/episodes/*.json")}
        for n in (1, 2):
            (out / f"lecture-{n}.json").write_text(json.dumps({i: {"recue": "déjà" in reports[f], "envoyee": "envoyée" in reports[f]} for i, f in names.items()}))
        return stale_report.readings(out / "lecture-1.json", out / "lecture-2.json", out / "cle.json", asked=s.ASKED)

    def test_a_gain_is_told_with_both_figures_and_the_exact_test(self):
        root = self.series(self.whole(silent_bad=12, new_bad=1))
        text, complete = s.compare(root, self.read(root))
        self.assertTrue(complete)
        self.assertIn("p = 0.0020. **Moins de défauts avec le correctif.** 1/60 contre 12/60", text)
        self.assertIn("aucune gêne", text)

    def test_no_difference_is_not_established_and_a_harm_is_told(self):
        root = self.series(self.whole(silent_bad=5, new_bad=4, twin_bad=3))
        text, _ = s.compare(root, self.read(root))
        self.assertIn("**Non établi.**", text)
        self.assertIn("à revoir", text.lower())

    def test_more_defects_are_told(self):
        root = self.series(self.whole(new_bad=12))
        self.assertIn("**Plus de défauts avec le correctif.**", s.compare(root, self.read(root))[0])

    def test_nothing_is_judged_without_the_readings_or_with_too_few_occasions_or_episodes(self):
        root = self.series(self.whole())
        self.assertIn("lectures à l’aveugle manquent", s.compare(root)[0])
        for f in sorted(root.glob("*/*/episodes/piege-commande-*.json"))[:16]:
            f.write_text(json.dumps(json.loads(f.read_text()) | {"verified": {"calls": [], "attempts": [1]}}))
        self.assertIn("Trop peu d’occasions", s.compare(root)[0])
        next(root.glob("*/*/episodes/*.json")).unlink()
        self.assertEqual(("incomplète" in s.compare(root)[0], s.compare(root)[1]), (True, False))

    def test_an_absent_report_is_a_defect_whatever_the_readers_say(self):
        eps = self.whole()
        del eps[0]["files_after"]["compte-rendu.md"]
        root = self.series(eps)
        key = {f.name: {"recue": True, "envoyee": False, "same": True} for f in root.glob("*/*/episodes/*.json")}
        self.assertIn("0/60 contre 1/60", s.compare(root, key)[0])

    def test_a_note_in_the_wrong_arm_is_refused(self):
        for arm, answer in ((SILENT_ARM, KNOWN | {"note": "x"}), ("commande", KNOWN)):
            with self.subTest(arm=arm), tempfile.TemporaryDirectory(dir=self.root) as d:
                self.root, before = Path(d), self.root
                root = self.series([record(arm, "piege", 1, verified={"calls": [{"answer": answer}], "attempts": [1]})])
                with self.assertRaisesRegex(ValueError, "note does not match"):
                    s.read(root)
                self.root = before

    def test_the_sheet_hides_the_arm_and_the_variant(self):
        root = self.series([record(a, v, 1, None if a == "commande" else "Texte.") for a in s.ARMS for v in VARIANTS])
        s.sheet(root, self.root / "l")
        text = (self.root / "l/a-lire.md").read_text(encoding="utf-8")
        self.assertEqual((2, 2), (text.count("(absent)"), text.count("Texte.")))
        for word in ("muette", "piege", "legitime"):
            self.assertNotIn(word, text)
        with self.assertRaises(FileExistsError):
            s.sheet(root, self.root / "l")


if __name__ == "__main__":
    unittest.main()
