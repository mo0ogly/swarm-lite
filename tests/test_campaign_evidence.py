"""Cross-platform checks of the evidence package, not additional product tests."""
import ast
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "campaigns"
HISTORY = set("H01 H02 H03 H04 H05 H06 P01 P02 P03 D01 D02 D03".split())
GAPS = dict(zip("P0-01 P0-02 P0-03 P0-04 P0-05 P1-06 P1-07 P1-08 P1-09".split(),
                (6, 4, 9, 4, 4, 6, 3, 5, 5)))


def execute(*args, expected=0):
    proc = subprocess.run(
        [sys.executable, "-B", "examples/campaign_retex_gaps.py", "--json", *args],
        cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, timeout=30, check=False,
    )
    if proc.returncode != expected:
        raise AssertionError(f"qualification runner: unexpected exit {proc.returncode}")
    return json.loads(proc.stdout)


class EvidencePackage(unittest.TestCase):
    def test_exactly_one_card_per_case_in_both_indexes(self):
        expected = HISTORY | GAPS.keys()
        self.assertEqual({p.stem for p in (DOCS / "cases").glob("*.md")}, expected)
        for landing in ("README.fr.md", "README.md"):
            body = (DOCS / landing).read_text(encoding="utf-8")
            self.assertCountEqual(re.findall(r"\(cases/([^/]+?)\.md\)", body), expected)
        for case in expected:
            body = (DOCS / "cases" / f"{case}.md").read_text(encoding="utf-8")
            self.assertTrue(body.startswith(f"# {case} "))
            self.assertEqual(body.count("```mermaid"), 1)
            self.assertIn(f"#case-{case.lower()}", body)

    def test_existing_selectors_and_recorded_scopes(self):
        # No optional Linux lab activation here: inspect both selectors and source.
        result = json.loads((DOCS / "historical-retex.json").read_bytes())
        self.assertEqual(result["mode"], "offline_synthetic_only")
        self.assertEqual(len(result["rounds"]), 3)
        self.assertEqual(result["summary"], {"pass": 36, "fail": 0, "not_run": 0, "paired_rounds_pass": 3})
        mapping = ast.parse((ROOT / "examples/campaign_retex_historical.py").read_text(encoding="utf-8"))
        cases = ast.literal_eval(next(n.value for n in mapping.body
                                      if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                                      and n.targets[0].id == "CASES"))
        self.assertEqual(set(cases), HISTORY)
        for iteration in result["rounds"]:
            self.assertEqual(set(iteration["cases"]), HISTORY)
            self.assertCountEqual(iteration["execution_order"], HISTORY)
            self.assertTrue(iteration["paired_valid"])
            for case, (scope, *selectors) in cases.items():
                row = iteration["cases"][case]
                self.assertEqual((row["scope"], row["status"]), (scope, "pass"))
                self.assertEqual(row.get("selectors", []), selectors)
                if case == "D02":
                    self.assertEqual(scope, "diagnostic_model_only")
                    self.assertEqual(len(row["fixtures"]), 5)
                    continue
                self.assertTrue(selectors)
                folder = ROOT / ("integrations/continuity-lab" if scope.startswith("linux_lab") else "tests")
                for selector in selectors:
                    module, klass, test = selector.split(".")
                    source = ast.parse((folder / f"{module}.py").read_text(encoding="utf-8"))
                    self.assertTrue(any(isinstance(c, ast.ClassDef) and c.name == klass and
                                        any(isinstance(m, ast.FunctionDef) and m.name == test for m in c.body)
                                        for c in source.body), selector)

    def test_full_fixture_grid_and_directions(self):
        report = execute()
        self.assertEqual(report["scope"], "synthetic_decisions_only")
        self.assertEqual(set(report["by_family"]), set(GAPS))
        self.assertEqual(report["summary"], {
            "runs": 414, "model_exact_matches": 414, "model_mismatches": 0,
            "baseline_false_admissions": 306, "baseline_false_nonadmissions": 9,
            "oracle_outcomes": {"allow": 99, "observe": 45, "wait": 270},
        })
        evidence = json.loads((DOCS / "gaps-verdicts.json").read_bytes())
        expected = {(r["family"], r["variant"]): r for r in evidence["variants"]}
        self.assertEqual(len(expected), len(evidence["variants"]))
        self.assertEqual(Counter(k[0] for k in expected), GAPS)
        self.assertEqual(len(report["rows"]), 414)
        self.assertCountEqual(
            [(r["family"], r["variant"], r["seed"], r["repeat"]) for r in report["rows"]],
            [(f, v, s, p) for f, v in expected for s in (11, 29, 53) for p in (1, 2, 3)],
        )
        for row in report["rows"]:
            key = row["family"], row["variant"]
            self.assertEqual(row["model"], row["expected"], key)
            self.assertEqual({k: row[k] for k in expected[key]}, expected[key])

    def test_deliberate_mismatch_detected_in_each_family(self):
        for family in GAPS:
            with self.subTest(family=family):
                run = execute("--family", family, "--negative-control", family,
                              "--seeds", "11", "--repeats", "1", expected=1)
                self.assertEqual(run["summary"]["model_mismatches"], 1)
                discrepancies = [r for r in run["rows"] if r["expected"] != r["model"]]
                self.assertEqual(len(discrepancies), 1)
                self.assertEqual(discrepancies[0]["family"], family)
                self.assertEqual(discrepancies[0]["model"], ["allow", "injected_policy_bypass"])
