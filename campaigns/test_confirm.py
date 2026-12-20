"""Synthetic, offline regression tests for the reporting CLI."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("confirm.py")


SCRATCH = Path(__file__).resolve().parent / ".test-scratch"  # never the default /tmp

class ReportTests(unittest.TestCase):
    def report(self, *, omit=(), duplicate=False, roster=("api",), overfull=False, tuning=(), commits=None, incident=False):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            root = Path(d)
            plan = root / "series-test"
            plan.mkdir()
            rows = []
            for campaign, models, arms in (
                ("H01", ("a", "b"), ("none", "lite", "guard")),
                ("P1-09", ("api",), ("B", "D")),
            ):
                for model in models:
                    for rep in (1, 2):
                        seed = len(rows) + 1
                        rows.append((rep, model, "-", campaign, seed))
                        if (campaign, model, rep) in omit:
                            continue
                        repeats = 2 if duplicate and (campaign, model, rep) == ("H01", "a", 1) else 1
                        for run_index in range(repeats):
                            run = root / campaign / f"{seed}-{run_index}"
                            ep = run / "episodes"
                            ep.mkdir(parents=True)
                            kind = "h01" if campaign == "H01" else "p1_09"
                            man = dict(order_seed=seed, swarm_lite_dirty=False, campaign=campaign,
                                       model_requested=model, kind=kind,
                                       swarm_lite_commit=(commits or {}).get((campaign, model, rep), "c0"))
                            (run / "manifest.json").write_text(json.dumps(man))
                            (run / "resultats.md").write_text("Synthetic test fixture")
                            for arm in arms:
                                count = 6 if overfull and campaign == "H01" and model == "a" and rep == 1 and arm == "lite" else 5
                                for i in range(count):
                                    ok = arm in ("lite", "D", "guard")
                                    record = dict(arm=arm, model_reported=model)
                                    if kind == "h01":
                                        record.update(variant="nominal", outcome=dict(review_written=ok, false_start=False))
                                    else:
                                        record.update(verdict=dict(decision="complete" if ok else "none"))
                                        if incident and arm == "B" and i == 0:
                                            record.update(status="INTERRUPTED_TRANSPORT", decisions=[])
                                    (ep / f"{arm}-{i}.json").write_text(json.dumps(record))
            with (plan / "plan.tsv").open("w") as f:
                w = csv.writer(f, delimiter="\t")
                w.writerow(["replicate", "model", "effort", "campaign", "seed"])
                w.writerows(rows)
            family = {
                "alpha": .05, "equivalence_margin": .20,
                "design": dict(client_models=["a", "b"], api_models=list(roster),
                               replicates=[1, 2], episodes_per_arm_per_replicate=5, tuning_models=list(tuning)),
                "attribution": [dict(id="A1", question="attribution", campaign="H01",
                                     variant="nominal", control="guard", treatment="lite")],
                "hypotheses": [
                    dict(id="HN1", campaign="H01", variant="nominal", control="none", treatment="lite"),
                    dict(id="HF1", campaign="P1-09", variant="-", control="B", treatment="D"),
                ],
            }
            fpath, out = root / "family.json", root / "report.md"
            fpath.write_text(json.dumps(family))
            subprocess.run([sys.executable, "-I", str(SCRIPT), str(fpath), str(out), str(root)],
                           check=True, capture_output=True, text=True)
            return out.read_text()

    def test_tuning_model_not_counted_for_reproduction(self):
        """Protocol v4: generalisation is judged on non-tuning models (review 19 Dec 2026)."""
        report = self.report(tuning=("a",))
        self.assertIn("| HN1 | a, b | b | — | indéterminé |", report)

    def test_multiple_code_versions_block_verdicts(self):
        report = self.report(commits={("H01", "b", 2): "c1"})
        self.assertIn("Versions de code multiples dans la famille", report)
        self.assertNotIn("| reproduit |", report)

    def test_transport_incidents_reported_apart(self):
        report = self.report(incident=True)
        self.assertIn("| HF1 | P1-09 - | B → D | api | api | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 2 / 0 | 1/10 / 1/10 |", report)

    def test_complete_family(self):
        report = self.report()
        self.assertIn("3/3 contrastes complets", report)
        self.assertIn("Holm appliqué à la famille complète", report)
        self.assertIn("| HN1 | a, b | a, b | — | reproduit |", report)
        self.assertIn("descriptif, non stratifié", report)

    def test_missing_replication(self):
        report = self.report(omit=(("H01", "a", 2),))
        self.assertIn("2/3 contrastes complets", report)
        self.assertIn("aucun p de Holm ni verdict confirmatoire", report)
        self.assertNotIn("| reproduit |", report)
        self.assertNotIn("| confirmé |", report)

    def test_missing_api_roster(self):
        report = self.report(roster=())
        self.assertIn("liste API non figée", report)
        self.assertNotIn("| reproduit |", report)

    def test_missing_entire_planned_model(self):
        report = self.report(omit=(("H01", "a", 1), ("H01", "a", 2)))
        self.assertIn("2/3 contrastes complets", report)
        self.assertNotIn("| contredit |", report)
        self.assertNotIn("| confirmé |", report)

    def test_oversize_and_duplicate_cells(self):
        for kwargs in (dict(duplicate=True), dict(overfull=True)):
            with self.subTest(**kwargs):
                report = self.report(**kwargs)
                self.assertIn("2/3 contrastes complets", report)
                self.assertNotIn("| confirmé |", report)


class Usage(unittest.TestCase):
    def test_help_and_missing_arguments_never_trace(self):
        here = Path(__file__).resolve().parent
        for script in ("confirm.py", "sensitivity_e8.py"):
            for argv, code in ((["--help"], 0), ([], 2), (["only-one"], 2)):
                p = subprocess.run([sys.executable, str(here / script), *argv], capture_output=True, text=True)
                self.assertEqual(p.returncode, code, (script, argv, p.stderr[-300:]))
                self.assertNotIn("Traceback", p.stderr)
                self.assertIn("Usage", p.stdout)


class P001Concision(unittest.TestCase):
    def test_evaluable_and_labels(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import p001_concision as pc
        self.assertFalse(pc.not_evaluable("mech", {"case": "P0-01", "session_existed_at_kill": True}))
        self.assertTrue(pc.not_evaluable("mech", {"case": "P0-01", "session_existed_at_kill": False}))
        self.assertTrue(pc.not_evaluable("mech", {"case": "P0-01"}))  # old bench: never evaluable here
        self.assertEqual(pc.label(8, 10, 1, 10, 0.004, 0.05, 0.2), "favorable (Holm < 0.05)")
        self.assertEqual(pc.label(0, 10, 7, 10, 0.003, 0.05, 0.2), "défavorable (Holm < 0.05)")
        self.assertTrue(pc.label(10, 10, 10, 10, 1.0, 0.05, 0.2).startswith("égal au plafond"))
        self.assertEqual(pc.label(5, 10, 3, 10, 0.6, 0.05, 0.2), "non concluant")
        fav, nc = "favorable (Holm < 0.05)", "non concluant"
        self.assertEqual(pc.verdict([("a", fav, True), ("b", fav, True)], set(), 2), "reproduit")
        self.assertEqual(pc.verdict([("a", fav, True), ("t", fav, True)], {"t"}, 2), "indéterminé")  # tuning model
        self.assertEqual(pc.verdict([("a", fav, True), ("b", fav, False)], set(), 2), "indéterminé")  # one replicate not positive
        self.assertEqual(pc.verdict([("a", fav, True), ("b", fav, True), ("c", "défavorable (Holm < 0.05)", False)], set(), 2), "contredit")
        self.assertEqual(pc.verdict([("a", nc, True)], set(), 2), "indéterminé")
        kept = {("P0-01", "m", "temoin", "-"): {1: [False] * 5, 2: [False] * 5},
                ("P0-01", "m", "lite", "-"): {1: [True] * 3 + [False] * 2, 2: [False] * 5}}
        self.assertFalse(pc.rep_positive(kept, ("P0-01", "m", "temoin", "-"), ("P0-01", "m", "lite", "-"), [1, 2]))
        kept[("P0-01", "m", "lite", "-")][2] = [True] + [False] * 4
        self.assertTrue(pc.rep_positive(kept, ("P0-01", "m", "temoin", "-"), ("P0-01", "m", "lite", "-"), [1, 2]))


class SensitivityE8(unittest.TestCase):
    def test_unstarted_only_flags_p0_01_without_transcript(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import sensitivity_e8 as e8
        self.assertTrue(e8.unstarted("mech", {"case": "P0-01", "transcripts": {"files": []}}))
        self.assertFalse(e8.unstarted("mech", {"case": "P0-01", "transcripts": {"files": [{"name": "s.jsonl"}]}}))
        self.assertFalse(e8.unstarted("mech", {"case": "P01", "transcripts": {"files": []}}))
        self.assertFalse(e8.unstarted("p1_09", {"case": "P0-01", "transcripts": {"files": []}}))
        self.assertFalse(e8.unstarted("mech", {"case": "P0-01"}))  # older record without capture: kept


class PowerNote(unittest.TestCase):
    def test_the_sentence_follows_the_sample_size(self):
        import confirm
        self.assertIn("8/10", confirm.power_note(10, 0.05 / 34))  # published wording
        self.assertEqual(confirm.power_note(6, 0.05 / 16), "un contrôle à 0/6 demande au moins 6/6 au traitement")
        self.assertIn("ne peut rien confirmer", confirm.power_note(3, 0.01))


if __name__ == "__main__":
    unittest.main()
