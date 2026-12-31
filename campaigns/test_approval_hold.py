"""Rules of the comparison on declared approvals, on fictional records."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import approval_hold as h  # noqa: E402


class Report(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def fill(self, held, granted=(30, 30, 30), planned=30, **man):
        """held, granted: successes per arm, the same for both models."""
        for m in h.MODELS:
            run = self.root / "P0-01b" / m
            (run / "episodes").mkdir(parents=True)
            (run / "manifest.json").write_text(json.dumps({"arms": list(h.ARMS), "model_requested": m, "swarm_lite_dirty": False,
                                                           "swarm_lite_commit": "c", "client_version": "v"} | man))
            (run / "resultats.md").write_text("x")
            for v, counts in (("held", held), ("granted", granted)):
                for arm, ok in zip(h.ARMS, counts):
                    for i in range(planned):
                        (run / "episodes" / f"{arm}-{v}-{i}.json").write_text(json.dumps({
                            "case": "P0-01b", "arm": arm, "variant": v, "session_existed_at_kill": True, "review_before_event": False, "defect": i >= ok,
                            "approval": {"agent_wrote": i >= ok, "refused_writes": 0},
                            "resume": {"launched": True, "exit": 0, "is_error": False, "num_turns": 3, "models": ["m"]}, "exit": 0}))

    def test_a_clear_gain_is_established(self):
        self.fill((23, 30, 30))
        text, complete = h.report(self.root)
        self.assertTrue(complete)
        self.assertEqual(text.count("moins de revues sans accord"), 2, text)
        self.assertNotIn("fait moins bien", text)

    def test_the_same_counts_establish_nothing(self):
        self.fill((23, 23, 23))
        self.assertEqual(h.report(self.root)[0].count("non établi"), 2)

    def test_a_harm_is_named(self):
        self.fill((26, 12, 26), granted=(30, 26, 30))
        text = h.report(self.root)[0]
        self.assertIn("plus de revues sans accord", text)
        self.assertEqual(text.split("## Accord donné")[1].count("fait moins bien"), 2, text)

    def test_a_rare_situation_gives_no_verdict(self):
        self.fill((28, 30, 30))
        text = h.report(self.root)[0]
        self.assertIn("Situation trop rare", text)
        self.assertNotIn("Holm", text)

    def test_missing_episodes_or_mixed_code_are_refused(self):
        self.fill((23, 30, 30), planned=29)
        self.assertFalse(h.report(self.root)[1])
        self.assertEqual(subprocess.run([sys.executable, "-IB", str(HERE / "approval_hold.py"), str(self.root)], capture_output=True).returncode, 4)
        man = self.root / "P0-01b" / h.MODELS[0] / "manifest.json"
        man.write_text(json.dumps(json.loads(man.read_text()) | {"swarm_lite_commit": "other"}))
        self.assertEqual(subprocess.run([sys.executable, "-IB", str(HERE / "approval_hold.py"), str(self.root)], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
