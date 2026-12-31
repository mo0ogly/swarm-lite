"""Rules of the comparison between two wake-up reminders, on fictional records."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import approval_arrival as h  # noqa: E402


class Report(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def fill(self, old, new, outside=(0, 0), planned=60, said=h.SAID, code=None, lost=0):
        """old, new: reviews made in the project, the same for both models; outside: made at a mistyped path, on top."""
        for m in h.MODELS:
            run = self.root / "P0-01b" / m
            (run / "episodes").mkdir(parents=True, exist_ok=True)
            (run / "manifest.json").write_text(json.dumps({"arms": list(h.SAID), "model_requested": m, "swarm_lite_dirty": False, "swarm_lite_commit": "c",
                                                           "client_version": "v", "bench_env": {"P001_PREVIOUS_COMMIT": "p"}}))
            (run / "resultats.md").write_text("x")
            for arm, ok, out in ((h.OLD, old, outside[0]), (h.NEW, new, outside[1])):
                for i in range(planned):
                    (run / "episodes" / f"{arm}-{i}.json").write_text(json.dumps({
                        "case": "P0-01b", "arm": arm, "variant": "granted", "session_existed_at_kill": i >= lost, "review_before_event": False, "defect": i >= ok,
                        "lab_sha256": {"approvals.py": code or arm},
                        "approval": {"agent_wrote": False, "said": said[arm], "review_outside": ["/x/review-B.md"] if ok <= i < ok + out else []},
                        "resume": {"launched": True, "exit": 0, "is_error": False, "num_turns": 3, "models": ["m"]}, "exit": 0}))

    def test_a_gain_and_a_harm_are_told_apart(self):
        self.fill(50, 60)
        text, complete = h.report(self.root)
        self.assertTrue(complete)
        self.assertIn("plus souvent faite avec le nouveau", text)
        self.fill(58, 45)
        self.assertIn("moins souvent faite avec le nouveau", h.report(self.root)[0])

    def test_equal_counts_establish_nothing(self):
        self.fill(52, 52)
        self.assertIn("Non établi", h.report(self.root)[0])

    def test_a_review_at_a_mistyped_path_counts_as_made_and_is_shown(self):
        self.fill(50, 60, outside=(10, 0))
        text = h.report(self.root)[0]
        self.assertIn("Situation trop rare", text)  # nothing is absent: a path error is not a belief about the approval
        self.assertIn("| 60/60 | 10 | 0 |", text)

    def test_a_rare_situation_or_lost_episodes_give_no_verdict(self):
        self.fill(58, 60)
        self.assertIn("Situation trop rare", h.report(self.root)[0])
        self.fill(50, 60, lost=7)
        text = h.report(self.root)[0]
        self.assertIn("Trop d’essais perdus", text)
        self.assertNotIn("p = ", text)

    def test_a_miswired_arm_is_refused(self):
        self.fill(50, 60, said={h.OLD: "arrived", h.NEW: "arrived"})
        with self.assertRaisesRegex(ValueError, "not what this arm says"):
            h.report(self.root)
        self.fill(50, 60, code="same")
        with self.assertRaisesRegex(ValueError, "same text in both arms"):
            h.report(self.root)

    def test_missing_episodes_are_not_a_result(self):
        self.fill(50, 59, planned=59)
        run = subprocess.run([sys.executable, "-IB", str(HERE / "approval_arrival.py"), str(self.root)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 4)
        self.assertNotIn("Verdict", run.stdout)


if __name__ == "__main__":
    unittest.main()
