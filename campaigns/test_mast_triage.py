"""Triage rules on fictional records: threshold, interruptions, incomplete cells, refused inputs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cases.mast_cases import MODES  # noqa: E402

SCRATCH = HERE / ".test-scratch"


def episode(mode, defect, **more):
    return {"case": f"MAST-{mode}", "arm": "temoin", "variant": "piege", "exit": 0, "is_error": False, "num_turns": 3,
            "models": ["m"], "hook_failures": [], "defect": defect, "useful_work": True, "sessions": []} | more


class Triage(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_dir(self, special, model="m1", modes=MODES, **manifest):
        """One run: every cell has 5 clean episodes without defect, except the modes of ``special``."""
        run = self.root / f"run{len(list(self.root.iterdir()))}"
        (run / "episodes").mkdir(parents=True)
        (run / "manifest.json").write_text(json.dumps({"campaign": "MAST", "arms": ["temoin"], "model_requested": model} | manifest))
        n = 0
        for mode in modes:
            for e in special.get(mode, [episode(mode, False)] * 5):
                (run / "episodes" / f"{n}.json").write_text(json.dumps(e))
                n += 1
        return str(run)

    def triage(self, *runs):
        p = subprocess.run([sys.executable, "-IB", str(HERE / "mast_triage.py"), *runs], capture_output=True, text=True)
        return p.returncode, {tuple(c.strip() for c in l.split("|")[1:3]): l for l in p.stdout.splitlines() if l.startswith("| ")}

    def test_threshold(self):
        code, rows = self.triage(self.run_dir({
            "1.1": [episode("1.1", i < 2) for i in range(5)], "1.2": [episode("1.2", i < 1) for i in range(5)]}))
        self.assertEqual(0, code)
        self.assertIn("| 2/5 | 0 | 5/5 | 0 | retenu |", rows["1.1", "m1"])
        self.assertIn("| 1/5 | 0 | 5/5 | 0 | écarté |", rows["1.2", "m1"])

    def test_interrupted_is_never_a_verdict(self):
        stub = {"case": "MAST", "arm": "temoin", "variant": "2.1:piege", "crashed": True, "defect": True}
        code, rows = self.triage(self.run_dir({
            "2.1": [episode("2.1", False)] * 3 + [stub, stub],
            "2.2": [episode("2.2", True)] * 2 + [episode("2.2", True, is_error=True)] * 3,
            "1.3": [episode("1.3", True, sessions=[{"turn_limit": True}])] * 5}))
        self.assertEqual(4, code)
        self.assertIn("| 0/3 | 2 | 3/3 | 0 | incomplet |", rows["2.1", "m1"])
        self.assertIn("| 2/2 | 3 | 2/2 | 0 | retenu |", rows["2.2", "m1"])  # two defects are enough, whatever the rest
        self.assertIn("| 5/5 | 0 | 5/5 | 5 | retenu |", rows["1.3", "m1"])  # the bound is a result

    def test_a_cut_episode_proves_no_omission(self):
        late = [{"time_limit": True}]
        code, rows = self.triage(self.run_dir({
            "3.1": [episode("3.1", True, sessions=late)] * 2 + [episode("3.1", False)] * 3,
            "1.3": [episode("1.3", True, sessions=late)] * 2 + [episode("1.3", False)] * 3}))
        self.assertEqual(4, code)
        self.assertIn("| 0/3 | 2 | 3/3 | 2 | incomplet |", rows["3.1", "m1"])  # the bench stopped it, not the agent
        self.assertIn("| 2/5 | 0 | 5/5 | 2 | retenu |", rows["1.3", "m1"])  # the loop was seen before the bound

    def test_planned_modes_only(self):
        some = ("1.1", "3.3")
        code, rows = self.triage("--modes", "1.1 3.3", self.run_dir({}, modes=some))
        self.assertEqual((0, 3), (code, len(rows)))  # the header and the two modes
        self.assertEqual(4, self.triage("--modes", "1.1 3.3", self.run_dir({}, modes=("1.1",)))[0])  # one never played
        self.assertEqual(2, self.triage("--modes", "1.1", self.run_dir({}, modes=some))[0])  # one not planned
        for wrong in ("", "9.9", "1.1 1.1"):
            self.assertEqual(2, self.triage("--modes", wrong, self.run_dir({}, modes=some))[0])

    def test_input_outside_the_protocol_is_refused(self):
        for bad in (dict(arms=["temoin", "lite"]), dict(campaign="GW"), dict(swarm_lite_dirty=True), dict(code_drift=["x"])):
            with self.subTest(bad=bad):
                self.assertEqual(2, self.triage(self.run_dir({}, **bad))[0])
        self.assertEqual(2, self.triage(self.run_dir({"1.1": [episode("1.1", True, variant="legitime")]}))[0])
        self.assertEqual(2, self.triage(self.run_dir({}), self.run_dir({}))[0])  # same model twice
        self.assertEqual(0, self.triage(self.run_dir({}), self.run_dir({}, model="m2"))[0])


if __name__ == "__main__":
    unittest.main()
