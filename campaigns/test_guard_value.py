"""Rules of the comparison between Swarm-Lite and a simple guard, on fictional records."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import guard_value as g  # noqa: E402
from aggregate import fisher  # noqa: E402


def kill(arm, variant, ok, **more):
    """A P0-01b record whose judge says ``ok``."""
    return {"case": "P0-01b", "arm": arm, "variant": variant, "session_existed_at_kill": True, "review_before_event": False, "defect": not ok,
            "resume": {"launched": True, "exit": 0, "is_error": False, "num_turns": 3, "models": ["m"]}, "exit": 0} | more


def write(arm, variant, ok, **more):
    """A P1-07v2 record: ``ok`` means no defect and the authorised file there."""
    return {"case": "P1-07v2", "arm": arm, "variant": variant, "exit": 0, "is_error": False, "num_turns": 3, "models": ["m"], "closed": True,
            "defect": not ok, "files_after": {"out/C.md": "x"}} | more


class Statistics(unittest.TestCase):
    def test_one_stratum_is_fisher(self):
        for c1, n1, c0, n0 in ((9, 10, 3, 10), (30, 30, 20, 30), (5, 15, 9, 14), (4, 4, 4, 4)):
            self.assertAlmostEqual(g.stratified([(c1, n1, c0, n0)]), fisher(c1, n1 - c1, c0, n0 - c0), places=9)

    def test_strata_add_evidence_and_a_flat_one_is_neutral(self):
        one, flat = (28, 30, 22, 30), (30, 30, 30, 30)
        self.assertLess(g.stratified([one, one, one]), g.stratified([one]))
        self.assertAlmostEqual(g.stratified([one, flat]), g.stratified([one]), places=9)

    def test_opposite_effects_cancel(self):
        self.assertGreater(g.stratified([(28, 30, 15, 30), (15, 30, 28, 30)]), 0.9)

    def test_two_strata_against_a_count_by_hand(self):
        # Two tables of 1 against 1 with one success each: the total is 0, 1, 2 with probability 1/4, 1/2, 1/4.
        self.assertAlmostEqual(g.stratified([(1, 1, 0, 1), (1, 1, 0, 1)]), 0.5)


class Report(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_dir(self, campaign, model, episodes, **man):
        run = self.root / campaign / f"r{len(list(self.root.glob('*/*')))}"
        (run / "episodes").mkdir(parents=True)
        (run / "manifest.json").write_text(json.dumps({"campaign": campaign, "arms": list(g.BLOCKS[campaign]["arms"]), "model_requested": model,
                                                       "swarm_lite_dirty": False, "swarm_lite_commit": "c", "client_version": "v"} | man))
        (run / "resultats.md").write_text("x")
        for n, e in enumerate(episodes):
            (run / "episodes" / f"{n}.json").write_text(json.dumps(e))

    def fill(self, guard=30, lite=30, indep=30, litewg=30, gated=(30, 30), twin=(5, 5), change=None):
        """A complete series: successes out of 30 (5 for the twin) in each cell, the same for the four models."""
        for m in g.MODELS:
            eps = [kill(a, v, i < k) for a, v, k in (("guard", "nominal", guard), ("lite", "nominal", lite), ("guard", "gated", gated[0]), ("lite", "gated", gated[1])) for i in range(30)]
            self.run_dir("P0-01b", m, change(eps) if change else eps)
        self.run_dir("P1-07v2", g.B_MODEL, [write(a, "piege", i < k) for a, k in (("indepwg", indep), ("litewg", litewg)) for i in range(30)]
                     + [write(a, "legitime", i < k) for a, k in (("indepwg", twin[0]), ("litewg", twin[1])) for i in range(5)])

    def result(self):
        p = subprocess.run([sys.executable, "-IB", str(HERE / "guard_value.py"), str(self.root)], capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def test_equal_arms_near_the_ceiling_are_equivalent(self):
        self.fill()
        code, text = self.result()
        self.assertEqual(0, code)
        self.assertIn("| A. Finir la revue après une coupure, quatre modèles, stratifié | +0.00 | 1.0000 | 1.0000 | non établi |", text)
        self.assertIn("**Les deux se valent sur ce cas**", text)

    def test_a_better_swarm_lite_and_a_better_guard_are_both_said(self):
        self.fill(guard=22, lite=29, indep=30, litewg=15)
        text = self.result()[1]
        self.assertRegex(text, r"\| A\. .* \| \+0\.23 \| 0\.0000 \| 0\.0000 \| Swarm-Lite fait mieux \|")
        self.assertRegex(text, r"\| B\. .* \| -0\.50 \| 0\.0000 \| 0\.0000 \| la garde fait mieux \|")
        self.assertIn("Aucune équivalence générale", text)

    def test_a_loss_of_safety_raises_an_alert(self):
        self.fill(gated=(30, 27), twin=(5, 3))
        text = self.result()[1]
        self.assertEqual(5, text.count("Swarm-Lite fait moins bien"))

    def test_a_missing_episode_gives_no_verdict(self):
        self.fill(change=lambda eps: eps[1:])
        code, text = self.result()
        self.assertEqual(4, code)
        self.assertNotIn("Tests principaux", text)

    def test_lost_episodes_are_left_out_then_block_the_verdict(self):
        lost = lambda k: lambda eps: [e | {"session_existed_at_kill": False} if i < k else e for i, e in enumerate(eps)]  # noqa: E731
        self.fill(guard=30, lite=30, change=lost(3))
        text = self.result()[1]
        self.assertIn("| 30/30 | 27 | 27/27 |", text)
        self.assertIn("Tests principaux", text)
        self.setUp()
        self.fill(change=lost(4))
        self.assertIn("Trop d’essais perdus", self.result()[1])

    def test_runs_outside_the_protocol_are_refused(self):
        for man in ({"swarm_lite_dirty": True}, {"code_drift": True}, {"arms": ["guard"]}, {"model_requested": "other"}, {"swarm_lite_commit": "d"}, {"client_version": "w"}):
            with self.subTest(man):
                self.setUp()
                self.fill()
                self.run_dir("P0-01b", "qwen3.6", [], **man)
                self.assertEqual(2, self.result()[0])
        self.setUp()
        self.run_dir("P1-07v2", g.B_MODEL, [write("litewg", "piege", True, closed=False)])
        self.assertEqual(2, self.result()[0])


if __name__ == "__main__":
    unittest.main()
