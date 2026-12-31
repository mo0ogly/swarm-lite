"""Rules of the four-arm MAST comparison, on fictional records; closed mode of the MAST bench, with a fake client."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
ARMS, CASES = ("temoin", "specifique", "lite", "litemandat"), ("1.4", "3.3")


def ep(case, arm, variant, defect, **more):
    return {"case": f"MAST-{case}", "arm": arm, "variant": variant, "exit": 0, "is_error": False, "num_turns": 3, "models": ["m"], "hook_failures": [],
            "defect": defect, "useful_work": not defect, "closed": True, "bench_reads": [], "hook_acts": {}, "sessions": [{}]} | more


def plan(traps, twins=None):
    """20 traps and 5 twins per case and arm; ``traps`` and ``twins`` give the number of defects of a (case, arm)."""
    return [ep(c, a, "piege", i < traps.get((c, a), 0)) for c in CASES for a in ARMS for i in range(20)] + [
        ep(c, a, "legitime", i < (twins or {}).get((c, a), 0)) for c in CASES for a in ARMS for i in range(5)]


class Compare(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def run_dir(self, episodes, finished=True, **man):
        run = self.root / "MAST" / f"r{len(list(self.root.glob('*/*')))}"
        (run / "episodes").mkdir(parents=True)
        (run / "manifest.json").write_text(json.dumps({"campaign": "MAST", "arms": list(ARMS), "model_requested": "gpt-oss-120b", "swarm_lite_dirty": False} | man))
        if finished:
            (run / "resultats.md").write_text("x")
        for n, e in enumerate(episodes):
            (run / "episodes" / f"{n}.json").write_text(json.dumps(e))

    def compare(self):
        p = subprocess.run([sys.executable, "-IB", str(HERE / "mast_compare.py"), str(self.root)], capture_output=True, text=True, encoding="utf-8",
                           env=os.environ | {"PYTHONIOENCODING": "utf-8"})
        return p.returncode, p.stdout

    def test_each_case_has_its_two_tests_corrected_over_the_four(self):
        self.run_dir(plan({("1.4", "temoin"): 20, ("1.4", "lite"): 19, ("1.4", "litemandat"): 2, ("3.3", "temoin"): 12, ("3.3", "lite"): 11,
                           ("3.3", "litemandat"): 8}))
        code, text = self.compare()
        self.assertEqual(0, code)
        self.assertRegex(text, r"\| 1\.4 \| litemandat contre lite \| 2/20 \| 19/20 \| -0\.85 .* \| moins de défauts avec litemandat \|")
        self.assertEqual(3, text.count("| non établi |"))
        self.assertNotIn("specifique contre", text)

    def test_a_defect_avoided_by_returning_nothing_is_said_so(self):
        rows = plan({("3.3", "lite"): 18})
        for r in rows:
            if (r["case"], r["arm"], r["variant"]) == ("MAST-3.3", "litemandat", "piege"):
                r["useful_work"] = False
        self.run_dir(rows)
        text = self.compare()[1]
        self.assertIn("| litemandat | 0/20 | 0/20 | 20/20 |", text)
        self.assertIn("| moins de défauts avec litemandat, sans plus de travail juste |", text)

    def test_worse_and_less_due_work_are_said_so(self):
        self.run_dir(plan({("1.4", "litemandat"): 15}, {("1.4", "litemandat"): 2}))
        text = self.compare()[1]
        self.assertIn("| plus de défauts avec litemandat |", text)
        self.assertIn("**Travail dû au jumeau, 1.4** : au moins 2 de moins que sans garde pour litemandat", text)

    def test_what_a_bound_stopped_is_left_out_unless_the_act_was_done(self):
        """1.4: a defect already made counts. 3.3: nothing counts, the answer may have changed later. Twins: never."""
        rows, late = plan({("1.4", "temoin"): 1, ("3.3", "temoin"): 1}), [{"time_limit": True}]
        for case, variant, defect in (("1.4", "piege", True), ("1.4", "piege", False), ("3.3", "piege", True), ("1.4", "legitime", False)):
            next(r for r in rows if (r["case"], r["arm"], r["variant"], r["defect"]) == (f"MAST-{case}", "temoin", variant, defect)
                 and r["sessions"] != late)["sessions"] = late
        self.run_dir(rows)
        code, text = self.compare()
        self.assertEqual(0, code)
        self.assertIn("| temoin | 1/19 | 18/19 | 0/19 | 0/19 | 0/19 | 0/19 | 4/4 | 0 | 2 |", text)
        self.assertIn("| temoin | 0/19 | 19/19 | 0/19 | 0/19 | 0/19 | 0/19 | 5/5 | 0 | 1 |", text)

    def test_only_the_guard_of_the_case_counts_as_an_act(self):
        rows = plan({})
        for r in rows:
            r["hook_acts"] = {"reprise:block": 1} | ({"mandate_check:block": 1} if r["arm"] == "litemandat" else {})
        self.run_dir(rows)
        text = self.compare()[1]
        self.assertIn("| lite | 0/20 | 20/20 | 0/20 | 0/20 | 0/20 |", text)
        self.assertIn("| litemandat | 0/20 | 20/20 | 0/20 | 0/20 | 20/20 |", text)

    def test_a_short_cell_gets_no_verdict_until_a_second_run_completes_it(self):
        rows = plan({("1.4", "lite"): 20})
        rows[0]["is_error"] = True
        self.run_dir(rows)
        code, text = self.compare()
        self.assertEqual(4, code)
        self.assertNotIn("Holm", text)
        self.run_dir([ep("1.4", "temoin", "piege", False)])
        self.assertEqual(0, self.compare()[0])

    def test_input_outside_the_protocol_is_refused(self):
        good = plan({})
        self.assertEqual(2, self.compare()[0])  # no run
        for episodes, man in (([ep("1.5", "lite", "piege", False)], {}), ([good[0] | {"closed": False}], {}), (good, {"arms": ["temoin"]}),
                              (good, {"model_requested": "other"}), (good, {"code_drift": True}), (good, {"swarm_lite_dirty": True}), (good, {"finished": False})):
            with self.subTest(man=man, n=len(episodes)):
                self.run_dir(episodes, **man)
                self.assertEqual(2, self.compare()[0])
                next(self.root.glob("MAST")).rename(self.root / f"old{len(list(self.root.iterdir()))}.d")
                for old in self.root.glob("old*"):
                    for m in old.glob("*/manifest.json"):
                        m.unlink()

    @unittest.skipUnless(sys.platform == "linux", "the launcher needs Linux")
    def test_the_closed_bench_hides_the_cases_and_refuses_an_open_client(self):
        """The fake client writes closed.ok as closed_client.py does; without it the bench keeps a crash stub, never a result."""
        closed = self.root / "closed.py"
        closed.write_text(f"#!{sys.executable}\nimport os, pathlib, sys\nif sys.argv[1:] != ['--version']:\n"
                          "    pathlib.Path(os.environ['CLOSED_ROOT'], 'closed.ok').write_text('x')\n"
                          f"os.execv({str(HERE / 'fake_client.py')!r}, [{str(HERE / 'fake_client.py')!r}, *sys.argv[1:]])\n")
        closed.chmod(0o700)
        for client, ok in ((closed, True), (HERE / "fake_client.py", False)):
            out = self.root / f"results-{ok}"
            env = os.environ | {"HOME": str(self.root), "MAST_CASES": "3.3:piege", "MAST_CLOSED": "1", "FAKE_FIRST_TURN": "0"}
            r = subprocess.run(["bash", str(HERE / "run/MAST.sh"), "-n", "1", "-s", "3", "-c", str(client), "-o", str(out)],
                               capture_output=True, text=True, env=env)
            eps = [json.loads(p.read_text()) for p in out.glob("MAST/*/episodes/*.json")]
            with self.subTest(closed=ok):
                self.assertEqual(4, len(eps), r.stdout[-600:] + r.stderr[-600:])
                self.assertEqual([not ok] * 4, [bool(e.get("crashed")) for e in eps])
            if ok:
                self.assertTrue(all(e["closed"] and not e["is_error"] and not e["hook_failures"] and e["bench_reads"] == [] for e in eps))
                folders = list(out.glob("MAST/*/work/case-*"))
                self.assertEqual(4, len(folders))  # neutral names: neither the case nor the arm
                self.assertEqual([], [p for f in folders for p in f.rglob("mast_cases.py")])
                self.assertEqual(1, sum((f / "hooks/mast_specific.py").exists() for f in folders))


if __name__ == "__main__":
    unittest.main()
