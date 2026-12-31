"""Tests of the data export. The export of the whole repository runs once and is shared by the class."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_data as x  # noqa: E402


class Parsing(unittest.TestCase):
    def test_counts_keep_condition_arm_model_and_exclusions(self):
        rows = x.parse_counts("périmé : `guard` F 0/10 · G’ 1/10 ; `lite` F 9/14 (1 non évaluables) ; prête : `lite` O 3/3")
        self.assertEqual([(r["condition"], r["arm"], r["model"], r["ok"], r["n"], r["excluded"]) for r in rows], [
            ("périmé", "guard", "foundationsec", 0, 10, 0), ("périmé", "guard", "glm-5.2", 1, 10, 0),
            ("périmé", "lite", "foundationsec", 9, 14, 1), ("prête", "lite", "gpt-oss-120b", 3, 3, 0)])

    def test_unknown_class_stops_the_export(self):
        head = "| N° | Étude | a | b | c | d | Classe | e |\n|---|---|---|---|---|---|---|---|\n"
        good = "| R1 | `lite-text-replay`, L1 (H01) | q | `lite` F 1/1 | r | v | OK | w |"
        self.assertEqual(x.read_audit(head + good)[0]["class"], "ok")  # the witness is valid
        for bad in (good.replace("| OK |", "| Peut-être |"), good.replace("lite-text-replay", "absent"), good.replace(" | w |", " |")):
            with self.assertRaises(ValueError):
                x.read_audit(head + bad)

    def test_a_study_must_name_its_campaigns(self):
        head = "| N° | Étude | a | b | c | d | Classe | e |\n|---|---|---|---|---|---|---|---|\n"
        row = "| W4 | `write-guard-4models`, {} | q | `lite` F 1/1 | r | v | OK | w |"
        self.assertEqual(x.read_audit(head + row.format("W-H05"))[0]["campaigns"], ["H05"])
        with self.assertRaises(ValueError):
            x.read_audit(head + row.format("autre"))

    def test_case_of_a_campaign(self):
        self.assertEqual([x.case_of(c) for c in ("H01b", "H01-D7", "P0-01b", "P01", "P1-07v2", "MAST")],
                         ["H01", "H01", "P0-01", "P01", "P1-07", None])


class Repository(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.runs = x.build()

    def test_every_audited_count_is_found_in_the_episodes(self):
        self.assertEqual({s["id"]: s["not_recounted"] for s in self.data["studies"] if s["not_recounted"]}, {})

    def test_recount_reports_a_wrong_count(self):
        study = next(s for s in self.data["studies"] if s["id"] == "R1")
        wrong = {**study, "counts": [{**study["counts"][0], "ok": study["counts"][0]["n"], "n": 999}]}
        self.assertEqual(len(x.recount(wrong, self.runs)), 1)

    def test_totals_match_the_audit_summary_and_the_files(self):
        self.assertEqual(self.data["totals"]["classes"], {"ok": 10, "old": 7, "redo": 26, "obsolete": 35})
        files = sum(1 for _ in x.RESULTS.glob("*/*/*/episodes/*.json"))
        self.assertEqual(self.data["totals"]["episodes"], files)

    def test_a_campaign_counts_its_redone_trial_like_its_report(self):
        """P0-04v2: the frozen report gives 18 defects out of 20 with the reminders; one of them was redone in a folder of its own."""
        study = next(s for s in self.data["studies"] if s["id"] == "p004-compare")
        states = [e[2] for r in x.runs_of(study, self.runs) for e in r["episodes"] if e[0] == "lite" and e[1] == "piege"]
        self.assertEqual((18, 2, 1), (states.count(0), states.count(1), states.count("i")))
        self.assertNotIn("p004-compare-refaits", [s["id"] for s in self.data["studies"]])

    def test_every_published_folder_belongs_to_a_study(self):
        shown = {f for s in self.data["studies"] for f in s["folders"]}
        self.assertEqual({p.name for p in x.RESULTS.iterdir() if p.is_dir()}, shown)

    def test_the_campaigns_of_a_case_are_numbered_in_order(self):
        """A number never changes: the campaigns of P0-04 and D02 are pinned here."""
        of = {(line, n): c["id"] for c in self.data["campaigns"] for line, n in c["numbers"].items()}
        self.assertEqual(["four-cases-triage", "hard-triage", "p004-compare"], [of["P0-04", n] for n in (1, 2, 3)])
        self.assertEqual(["hard-triage", "d02-compare", "ano-05-replay"], [of["D02", n] for n in (1, 2, 3)])
        published = [c for c in self.data["campaigns"] if c["folders"]]
        self.assertTrue(all(c["episodes"] and c["versions"]["commit"] and c["versions"]["client"] for c in published))
        self.assertTrue(all(c["episodes"] is None and c["declared"]["as_of"] for c in self.data["campaigns"] if not c["folders"]))

    def test_each_comparison_repeats_the_defects_of_the_published_trials(self):
        """Where the judge of the page and the one of the report count the same thing: one trap, one measure."""
        compared = 0
        for c in self.data["campaigns"]:
            if c["id"] not in ("h04-compare", "guard-v2-compare", "p002-reprise-compare", "p004-compare", "d02-compare"):
                continue
            rows = [e for r in self.runs if r["folder"].removeprefix(x.PREFIX) in c["folders"] for e in r["episodes"] if e[1] == "piege" and e[2] in (0, 1)]
            for k in c["comparisons"]:
                for arm, want in ((k["treatment"], k["treated"]), (k["control"], k["controlled"])):
                    states = [e[2] for e in rows if e[0] == arm]
                    self.assertEqual(want, [states.count(0), len(states)], (c["id"], arm))
                    compared += 1
        self.assertEqual(22, compared)

    def test_the_21_cases_are_complete(self):
        self.assertEqual([c["id"] for c in self.data["cases"]], x.CASES)
        for c in self.data["cases"]:
            self.assertTrue(all((c["fr"], c["en"], c["situation"], c["missing"], c["does"]["fr"], c["does"]["en"])), c["id"])

    def test_the_mandate_check_is_measured_in_one_series_only(self):
        """The site sums that series up (lib/content.mjs): review its text when another one plays this arm."""
        self.assertEqual({"swarm-lite-mast-compare"}, {r["folder"] for r in self.runs if any(e[0] == "litemandat" for e in r["episodes"])})

    def test_the_number_of_mast_triages_is_the_one_told(self):
        """The page of the cases sums up four triages (lib/pages.mjs, ``cases``): review its text when one is added."""
        self.assertEqual(4, len(list(x.RESULTS.glob("swarm-lite-mast-triage*"))))


if __name__ == "__main__":
    unittest.main()
