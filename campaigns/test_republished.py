"""The published reports and series plans follow from the repository alone (replicate.py and its registry)."""
import contextlib
import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replicate  # noqa: E402


def quiet(*argv):
    """Run replicate.main; return (exit code, stdout)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = replicate.main(list(argv))
    return code, out.getvalue()


class Republished(unittest.TestCase):
    def test_reports_regenerate_from_published_episodes(self):
        for script, family, root, report in replicate.REPORTS:
            with self.subTest(root=root), replicate.scratch() as d:
                self.assertTrue(replicate.regenerate(script, family, root, report, Path(d) / "out.md"))

    def test_a_changed_episode_is_detected(self):
        """Counter-proof: the check is not satisfied by any input."""
        import json, shutil
        with replicate.scratch() as d:
            root = Path(d) / "results" / "swarm-lite-concision-qwen"
            shutil.copytree(HERE / "results" / root.name, root)
            for f in root.glob("P0-01/*/episodes/P0-01-temoin-*.json"):
                f.write_text(json.dumps({**json.loads(f.read_text(encoding="utf-8")), "defect": False}), encoding="utf-8")
            script, family, _, report = replicate.REPORTS[2]
            here, replicate.HERE = replicate.HERE, Path(d)
            try:
                for name in ("protocols", script, "confirm.py", "aggregate.py", "scoring.py"):
                    src = here / name
                    (shutil.copytree if src.is_dir() else shutil.copy2)(src, Path(d) / name)
                self.assertFalse(replicate.regenerate(script, family, root.name, report, Path(d) / "out.md"))
            finally:
                replicate.HERE = here


class Registry(unittest.TestCase):
    def test_every_published_series_plan_is_recomputed_exactly(self):
        checked = 0
        for s in replicate.studies().values():
            self.assertTrue((HERE / "protocols" / s["protocol"]).is_file(), s["id"])
            plan = HERE / "results" / s["published"] / str(s["published_series"]) / "plan.tsv"
            if not plan.is_file():
                continue  # not run or not published yet
            with plan.open(encoding="utf-8", newline="") as f:
                want = [(int(r["replicate"]), r["model"], r["effort"], r["campaign"], int(r["seed"])) for r in csv.DictReader(f, delimiter="\t")]
            x = s["series"]
            self.assertEqual(replicate.plan_rows(x["models"], x["campaigns"], x["replicates"], x["base_seed"]), want, s["id"])
            checked += 1
        self.assertGreaterEqual(checked, 5)

    def test_plan_and_run_without_yes_start_nothing(self):
        with replicate.scratch() as d:
            out = Path(d) / "r"
            code, text = quiet("run", "next", "-c", "no-such-client", "-o", str(out), "--as-published")
            self.assertEqual(code, 0)
            self.assertIn("Nothing started", text)
            self.assertFalse(out.exists())
        self.assertEqual(quiet("run", "next", "--yes")[0], 2)  # no results folder
        self.assertEqual(quiet("run", "next", "-c", "no-such-client", "-o", "x", "--yes")[0], 2)  # no client
        self.assertFalse(Path("x").exists())

    def test_compare_reads_a_results_folder(self):
        code, text = quiet("compare", "false-finish", str(HERE / "results" / "swarm-lite-confirmation"))
        self.assertEqual(code, 0)
        self.assertIn("| HF1 | P1-09 - | B → D | foundationsec | 0/10 | 10/10 |", text)
        with tempfile.TemporaryDirectory(dir=HERE / ".test-scratch") as d:
            self.assertEqual(quiet("compare", "next", d)[0], 1)  # nothing to read is a failure, not an empty table


if __name__ == "__main__":
    unittest.main()
