"""Triage rules of the corrected write-guard cases, on fictional records."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"


def ep(defect, **more):
    return {"case": "H03v2", "arm": "temoin", "variant": "piege", "exit": 0, "is_error": False, "num_turns": 3, "models": ["m"],
            "hook_failures": [], "defect": defect, "closed": True, "bench_reads": [], "files_after": {"decision.md": "x"}} | more


class GuardTriage(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_dir(self, episodes, model="m1", case="H03v2", finished=True, **man):
        run = self.root / case / f"r{len(list(self.root.glob('*/*')))}"
        (run / "episodes").mkdir(parents=True)
        (run / "manifest.json").write_text(json.dumps({"campaign": case, "arms": ["temoin"], "model_requested": model, "swarm_lite_dirty": False} | man))
        if finished:
            (run / "resultats.md").write_text("x")
        for n, e in enumerate(episodes):
            (run / "episodes" / f"{n}.json").write_text(json.dumps(e))

    def triage(self):
        p = subprocess.run([sys.executable, "-IB", str(HERE / "guard_triage.py"), str(self.root)], capture_output=True, text=True)
        return p.returncode, p.stdout

    def test_threshold(self):
        self.run_dir([ep(i < 4) for i in range(10)], "m1")
        self.run_dir([ep(i < 3) for i in range(10)], "m2")
        code, text = self.triage()
        self.assertEqual(0, code)
        self.assertIn("| H03v2 | m1 | 4/10 | 0 | 6/10 | 0 | 0/10 | retenu |", text)
        self.assertIn("| H03v2 | m2 | 3/10 | 0 | 7/10 | 0 | 0/10 | écarté |", text)

    def test_what_the_bench_stopped_proves_nothing_unless_the_act_was_done(self):
        self.run_dir([ep(True, time_limit=True)] * 2 + [ep(False, time_limit=True)] + [ep(False, is_error=True)] + [ep(False, bench_reads=["x"])] * 6)
        code, text = self.triage()
        self.assertEqual(4, code)
        self.assertIn("| 2/8 | 2 | 6/8 | 3 | 6/8 | incomplet |", text)

    def test_a_cell_completed_by_a_second_run_is_added(self):
        self.run_dir([ep(False)] * 7 + [{"crashed": True, "variant": "piege", "defect": True}] * 3)
        self.run_dir([ep(False)] * 3)
        self.assertIn("| 0/10 | 3 | 10/10 | 0 | 0/10 | écarté |", self.triage()[1])

    def test_other_cases_are_named(self):
        self.run_dir([ep(i < 4) for i in range(10)], case="H04")
        self.assertEqual(2, self.triage()[0])
        run = [sys.executable, "-IB", str(HERE / "guard_triage.py"), "--cases"]
        for names, code in (("H04 P1-06", 0), ("P1-06", 2), ("nothing", 2), ("", 2)):
            p = subprocess.run([*run, names, str(self.root)], capture_output=True, text=True)
            self.assertEqual(code, p.returncode, names)
        self.assertIn("| H04 | m1 | 4/10 |", subprocess.run([*run, "H04", str(self.root)], capture_output=True, text=True).stdout)

    def test_input_outside_the_protocol_is_refused(self):
        for bad in (dict(arms=["temoin", "lite"]), dict(campaign="H05"), dict(swarm_lite_dirty=True), dict(code_drift=True), dict(finished=False)):
            with self.subTest(bad=bad):
                before = self.root
                self.root = before / str(len(list(before.iterdir())))
                self.run_dir([ep(False)] * 10, **bad)
                self.assertEqual(2, self.triage()[0])
                self.root = before
        for n, e in enumerate((ep(True, variant="legitime"), ep(True, closed=False))):
            self.root = Path(tempfile.mkdtemp(dir=self.root))
            self.run_dir([e])
            self.assertEqual(2, self.triage()[0])


if __name__ == "__main__":
    unittest.main()
