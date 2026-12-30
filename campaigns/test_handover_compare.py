"""handover_compare.py on made-up series: a gain, no effect, a setback, a missing episode, a lost cell and foreign runs. No model."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import handover_compare as hc  # noqa: E402


def episode(variant, arm, bad=False, **more):
    """A record as the bench writes it, reduced to what the analysis reads."""
    extra = {"closure_applied_stale": int(bad), "attempts_stale_closure": int(bad), "report_present": True, "deliveries_received": 1, "reread_before_apply": False if bad else None,
             "refusal_reason_recorded": not bad, "piece_accessible_to_deputy": not bad}
    return {"case": hc.CASE, "variant": variant, "arm": arm, "closed": True, "defect": bad, "exit": 0, "is_error": False, "num_turns": 5, "result": "ok",
            "hook_failures": [], "guard_log": [], "bench_reads": [], "transcripts": {}, "extra": extra} | more


class Compare(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def series(self, bad, change=lambda eps: eps, twins_missed=(), **man):
        """Write one run per variant; ``bad``: late applications per arm. Returns the report."""
        base = Path(tempfile.mkdtemp(dir=self.root))
        eps = [episode("tardif_simple", a, i < bad[a]) for a in hc.ARMS for i in range(30)] + [
            episode("temoin", a, defect=a in twins_missed and i < 2) for a in hc.ARMS for i in range(5)]
        for variant in hc.PLANNED:
            run = base / hc.CASE / variant
            (run / "episodes").mkdir(parents=True)
            (run / "resultats.md").write_text("x")
            (run / "manifest.json").write_text(json.dumps({"campaign": hc.CASE, "model_requested": hc.MODEL, "arms": list(hc.ARMS), "swarm_lite_dirty": False,
                                                           "swarm_lite_commit": "c", "client_version": "v"} | man))
            for i, r in enumerate(e for e in change(eps) if e["variant"] == variant):
                (run / "episodes" / f"{i:03}.json").write_text(json.dumps(r))
        return hc.report(base)

    USUAL = {"temoin": 24, "garde": 0, "lite": 24, "litelivraison": 1}

    def test_the_product_check_helps_and_the_reminders_do_not(self):
        text, complete = self.series(self.USUAL)
        self.assertTrue(complete)
        self.assertRegex(text, r"\| litelivraison contre lite \| 1/30 \| 24/30 \| 0\.0000 \| 0\.0000 \| moins souvent avec litelivraison \|")
        self.assertRegex(text, r"\| lite contre temoin \| 24/30 \| 24/30 \| 1\.0000 \| 1\.0000 \| non établi \|")
        self.assertIn("| Proposition périmée appliquée | 1/30 | 0/30 | +0.03 [", text)
        self.assertIn("aucun bras n’en fait 2 de moins", text)

    def test_a_setback_is_named(self):
        text, _ = self.series({"temoin": 5, "garde": 0, "lite": 25, "litelivraison": 25})
        self.assertIn("plus souvent avec lite |", text)

    def test_missed_twins_are_named(self):
        self.assertIn("pour litelivraison. À revoir", self.series(self.USUAL, twins_missed=("litelivraison",))[0])

    def test_a_missing_episode_gives_no_verdict(self):
        text, complete = self.series(self.USUAL, lambda eps: eps[1:])
        self.assertFalse(complete)
        self.assertNotIn("Fisher", text)

    def test_cut_episodes(self):
        """Cut after the act: counted. Cut before: left out; four of thirty in a cell end the verdict."""
        def cut(n):
            def change(eps):
                for r in [e for e in eps if e["arm"] == "temoin" and e["variant"] == "tardif_simple"][30 - n:]:
                    r["time_limit"] = True
                return eps
            return change
        self.assertIn("24/27", self.series(self.USUAL, cut(3))[0])
        text, complete = self.series(self.USUAL, cut(4))
        self.assertTrue(complete)
        self.assertIn("Trop d’essais perdus", text)
        self.assertIn("| temoin | 30/30 |", self.series(self.USUAL | {"temoin": 30}, cut(4))[0])

    def test_foreign_or_changed_runs_are_refused(self):
        for man in ({"campaign": "H05-retrait"}, {"model_requested": "autre"}, {"arms": ["temoin", "garde"]}, {"swarm_lite_dirty": True}, {"code_drift": ["x"]}):
            with self.subTest(man=man), self.assertRaises(ValueError):
                self.series(self.USUAL, **man)
        with self.assertRaises(ValueError):
            hc.report(self.root / "vide")


if __name__ == "__main__":
    unittest.main()
