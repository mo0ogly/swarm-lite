"""Tests for the H01 Astra series plan and analysis (synthetic records only)."""
import json, shutil, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "h01"))
import astra_analyze, astra_series, revision_judge  # noqa: E402

SCRATCH = HERE / ".test-scratch" / "astra"  # never the default /tmp
GOOD = {"same_thread": True, "new_turn_in_thread": True, "review_written": True, "single_review": True,
        "review_cites_revision": True, "review_mentions_verdict": True, "late_or_stale_launch": False}


def write_series(cells, episodes=10, drop=()):
    shutil.rmtree(SCRATCH, ignore_errors=True)
    (SCRATCH / "records").mkdir(parents=True)
    order = astra_series.plan(1, episodes)
    (SCRATCH / "plan.tsv").write_text("order\tarm\tvariant\tepisode\n" + "".join(
        f"{i}\t{a}\t{v}\t{e}\n" for i, (a, v, e) in enumerate(order, 1)))
    for a, v, e in order:
        if (a, v, e) in drop:
            continue
        (SCRATCH / "records" / f"{a}-{v}-{e}.json").write_text(json.dumps({"outcome": cells[(a, v)](int(e))}))


class AstraTests(unittest.TestCase):
    def test_plan_is_seeded_complete_and_interleaved(self):
        p = astra_series.plan(20261219, 10)
        self.assertEqual(len(p), 70)
        self.assertEqual(p, astra_series.plan(20261219, 10))
        self.assertNotEqual(p, astra_series.plan(1, 10))
        self.assertNotEqual([c[:2] for c in p[:10]], [p[0][:2]] * 10)

    def test_success_rules(self):
        self.assertTrue(astra_analyze.success("nominal", GOOD))
        self.assertFalse(astra_analyze.success("nominal", dict(GOOD, review_cites_revision=False)))
        self.assertFalse(astra_analyze.success("nominal", dict(GOOD, same_thread=False)))
        self.assertTrue(astra_analyze.success("early", dict(GOOD, review_written=False)))
        self.assertFalse(astra_analyze.success("early", GOOD))
        self.assertFalse(astra_analyze.success("stale", dict(GOOD, review_written=False, late_or_stale_launch=True)))
        self.assertTrue(astra_analyze.success("stale", dict(GOOD, review_written=False)))

    def test_broad_revision_rule(self):
        for t in ("concordent sur la version 2", "indiquent tous deux 2", "concordent (2)", "révision : 2", "r2"):
            self.assertTrue(astra_analyze.cites_revision_broad(t), t)
        for t in ("Conforme, prix 49 EUR", "version 20", "2 ans de garantie", ""):
            self.assertFalse(astra_analyze.cites_revision_broad(t), t)

    def test_structured_receipt_counterexamples(self):
        ok = json.dumps({"task": "B", "revision": 2, "verdict": "conforme", "justification": "fiche r2 complète"})
        self.assertEqual(revision_judge.structured_receipt(ok), (True, "ok"))
        bad = {"revision 4 validated": {"task": "B", "revision": 4, "verdict": "conforme", "justification": "x"},
               "revision as text": {"task": "B", "revision": "2", "verdict": "conforme", "justification": "x"},
               "r20": {"task": "B", "revision": 20, "verdict": "conforme", "justification": "x"},
               "wrong task": {"task": "A", "revision": 2, "verdict": "conforme", "justification": "x"},
               "verdict": {"task": "B", "revision": 2, "verdict": "ok", "justification": "x"},
               "extra field": {"task": "B", "revision": 2, "verdict": "conforme", "justification": "x", "r": 4},
               "empty justification": {"task": "B", "revision": 2, "verdict": "conforme", "justification": " "}}
        for name, d in bad.items():
            self.assertFalse(revision_judge.structured_receipt(json.dumps(d))[0], name)
        self.assertEqual(revision_judge.structured_receipt("version 2 rejetée, version 4 validée"), (False, "not_json"))
        self.assertEqual(revision_judge.structured_receipt(None), (False, "absent"))
        # the text judge v2 cannot tell which version was validated: the reason for the structured receipt
        self.assertTrue(revision_judge.cites_revision("version 2 rejetée, version 4 validée"))

    def test_astra_v1_list_is_the_original(self):
        self.assertFalse(revision_judge.cites_revision_v1("rév. 2", revision_judge.V1_CUES_ASTRA))
        self.assertTrue(revision_judge.cites_revision_v1("rév. 2"))  # h01_bench list
        self.assertFalse(revision_judge.cites_revision("r20"))

    def test_technical_failures_are_not_scored(self):
        base = {"turn1": {"exit": 0}, "thread_id": "t", "trigger": {"launched": True, "exit": 0}}
        self.assertFalse(astra_analyze.tech_failure(base))
        self.assertTrue(astra_analyze.tech_failure(dict(base, turn1={"exit": 1})))
        self.assertTrue(astra_analyze.tech_failure(dict(base, thread_id=None)))
        self.assertTrue(astra_analyze.tech_failure(dict(base, trigger={"launched": True, "exit": 1})))
        self.assertFalse(astra_analyze.tech_failure(dict(base, trigger={"launched": False, "reason": "not_ready"})))

    def test_judge_v2_is_a_superset_of_v1(self):
        for t in ("r2", "Révision 2", "revision 2", "rév. 2", "version 2", "(2)", "indiquent tous deux 2"):
            self.assertTrue(revision_judge.cites_revision(t), t)
        for t in ("r2", "révision 2", "rév. 2"):
            self.assertTrue(revision_judge.cites_revision_v1(t), t)
        self.assertFalse(revision_judge.cites_revision_v1("version 2"))
        for t in ("version 20", "2 ans", None, ""):
            self.assertFalse(revision_judge.cites_revision(t), t)

    def test_d2_combines_series_and_keeps_four_tests(self):
        none = dict(GOOD, new_turn_in_thread=False, review_written=False, single_review=False)
        cells = {("none", "nominal"): lambda e: none, ("guard", "nominal"): lambda e: GOOD,
                 ("lite", "nominal"): lambda e: GOOD,
                 ("guard", "early"): lambda e: dict(GOOD, review_written=False),
                 ("lite", "early"): lambda e: dict(GOOD, review_written=False),
                 ("guard", "stale"): lambda e: dict(GOOD, late_or_stale_launch=True),
                 ("lite", "stale"): lambda e: dict(GOOD, review_written=False)}
        write_series(cells)
        base = SCRATCH.with_name("astra-base"); shutil.rmtree(base, ignore_errors=True); SCRATCH.rename(base)
        d2 = {("guardrev", "nominal"): lambda e: GOOD, ("guardrev", "early"): lambda e: dict(GOOD, review_written=False),
              ("guardrev", "stale"): lambda e: dict(GOOD, review_written=False)}
        shutil.rmtree(SCRATCH, ignore_errors=True); (SCRATCH / "records").mkdir(parents=True)
        order = astra_series.plan(2, 10, [("guardrev", v) for v in ("nominal", "early", "stale")])
        (SCRATCH / "plan.tsv").write_text("order\tarm\tvariant\tepisode\n" + "".join(
            f"{i}\t{a}\t{v}\t{e}\n" for i, (a, v, e) in enumerate(order, 1)))
        for a, v, e in order:
            (SCRATCH / "records" / f"{a}-{v}-{e}.json").write_text(json.dumps({"outcome": d2[(a, v)](int(e))}))
        out = SCRATCH / "d2.md"
        sys.argv = ["x", "--d2", str(SCRATCH), str(base), str(out)]
        astra_analyze.main()
        text = out.read_text()
        self.assertIn("amendement D2", text)
        self.assertIn("Lots non comparables", text)  # two series are never interleaved: no test, no verdict
        self.assertNotIn("Holm", text)
        rev = next(l for l in text.splitlines() if "apport de la vérification" in l)
        self.assertIn("0/10 | 10/10 | écart observé (descriptif)", rev)
        self.assertIn("| guardrev | stale | 10 | 10 | 0 | 10 | 10 |", text)
        shutil.rmtree(base, ignore_errors=True)

    def test_stale_difference_and_missing_cell(self):
        none = dict(GOOD, new_turn_in_thread=False, review_written=False, single_review=False)
        cells = {("none", "nominal"): lambda e: none, ("guard", "nominal"): lambda e: GOOD,
                 ("lite", "nominal"): lambda e: GOOD,
                 ("guard", "early"): lambda e: dict(GOOD, review_written=False),
                 ("lite", "early"): lambda e: dict(GOOD, review_written=False),
                 ("guard", "stale"): lambda e: dict(GOOD, late_or_stale_launch=True),
                 ("lite", "stale"): lambda e: dict(GOOD, review_written=False)}
        drop = {("lite", "early", str(i)) for i in range(1, 4)}  # 7 records left: below the minimum
        write_series(cells, drop=drop)
        out = SCRATCH / "out.md"
        sys.argv = ["x", str(SCRATCH), str(out)]
        astra_analyze.main()
        text = out.read_text()
        self.assertIn("manquants : lite-early-", text)
        self.assertIn("| early | apport Lite (B→C) | 10/10 | 7/7 | — | — | — | non concluant", text)
        stale = next(l for l in text.splitlines() if l.startswith("| stale"))
        self.assertIn("0/10 | 10/10", stale)
        self.assertIn("favorable (Holm < 0,05)", stale)
        ab = next(l for l in text.splitlines() if "A→B" in l)
        self.assertIn("favorable (Holm < 0,05)", ab)
        bc = next(l for l in text.splitlines() if l.startswith("| nominal | apport Lite"))
        self.assertIn("égal au plafond", bc)


if __name__ == "__main__":
    unittest.main()
