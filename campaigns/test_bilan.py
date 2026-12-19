"""Bilan labels are symmetric and never imply significance by themselves (review 19 Dec 2026)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bilan  # noqa: E402


class Usage(unittest.TestCase):
    def test_options_are_never_an_output_file(self):
        here = Path(__file__).resolve().parent
        for argv, code in ((["--help"], 0), (["-h"], 0), ([], 2), (["-x", "OUT"], 2)):
            sys.argv = ["bilan.py", *argv]
            self.assertEqual(bilan.main(), code)
        self.assertFalse((here / "--help").exists() or (here.parent / "--help").exists())


class E8(unittest.TestCase):
    def test_old_p0_01_rows_are_flagged_new_bench_rows_are_not(self):
        import json, shutil
        scratch = Path(__file__).resolve().parent / ".test-scratch" / "bilan-e8"
        shutil.rmtree(scratch, ignore_errors=True)
        for name, extra in (("old", {}), ("new", {"kill_mode": "session", "session_existed_at_kill": True})):
            run = scratch / name / "P0-01" / "20261219T000000Z-m"
            (run / "episodes").mkdir(parents=True)
            for arm in ("temoin", "lite"):
                (run / "episodes" / f"P0-01-{arm}-1.json").write_text(json.dumps(
                    dict({"case": "P0-01", "arm": arm, "defect": arm == "temoin", "review": arm == "lite"}, **extra)))
            rows = bilan.condition_rows("P0-01", "m", [(None, "lab", "mech", run, 1)], __import__("collections").Counter())
            self.assertEqual(any(bilan.E8_LABEL in r for r in rows), name == "old", (name, rows))
        shutil.rmtree(scratch, ignore_errors=True)


class Labels(unittest.TestCase):
    def test_symmetric_one_episode_gaps(self):
        up, _, p_up = bilan.evaluate((2, 3), (3, 3), None)
        down, _, p_down = bilan.evaluate((3, 3), (2, 3), None)
        self.assertEqual(up, "plus haut, non significatif")
        self.assertEqual(down, "plus bas, non significatif")
        self.assertEqual(p_up, p_down)

    def test_significance_only_with_p(self):
        label, delta, p = bilan.evaluate((0, 5), (5, 5), (5, 5))
        self.assertEqual(label, "favorable (p < 0,05 non corrigé) ; garde min au moins égale")
        self.assertTrue(delta.startswith("+1.00 ["))
        self.assertEqual(p, "0.008")

    def test_unequal_denominators_use_rates(self):
        label, delta, _ = bilan.evaluate((3, 3), (2, 6), None)  # rate gap -0.67, p = 0.167
        self.assertEqual(label, "plus bas, non significatif")
        self.assertTrue(delta.startswith("-0.67"))

    def test_floor_ceiling_and_missing(self):
        self.assertEqual(bilan.evaluate((0, 3), (0, 3), None)[0], "défaut persistant")
        self.assertEqual(bilan.evaluate((3, 3), (3, 3), None)[0], "sans dommage (plafond)")
        self.assertEqual(bilan.evaluate((3, 3), None, None)[0], "défaut non reproduit (Lite non lancé)")


if __name__ == "__main__":
    unittest.main()
