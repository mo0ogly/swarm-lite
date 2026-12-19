"""Tests for the H01 Astra series plan and analysis (synthetic records only)."""
import json, shutil, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "h01"))
import astra_analyze, astra_series  # noqa: E402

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
