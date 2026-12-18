"""P1-09 regressions: false completion, partial result, stale proof, repeated check.

States mirror the SecondChance BFCL-033 shape observed on 2026-12-18 (report and
word count left at the virtual root instead of /communal/ and /shared/). They
are synthetic: no engine, agent or real service is involved.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import graph_check
from postcheck import COMPLETE, INCOMPLETE, REFUSED, digest, evaluate, labels

REPORT = "Annual Report 2023 draft prepared for the shared review folder"  # 10 words
SPEC = {"version": 1, "files": [
    {"id": "report", "name": "Annual_Report_2023.docx", "folder": "/communal/"},
    {"id": "count", "name": "report_word_count.txt", "folder": "/shared/",
     "count_words_of": "report"},
]}
PIN = digest(SPEC)


def observe(files):
    """Build a self-consistent cold observation and its current state digest."""
    return {"version": 1, "state_sha256": digest(files), "files": files}, digest(files)


def failing(result):
    return sorted(f"{c['file']}.{c['criterion']}" for c in result["criteria"] if not c["ok"])


class Postcheck(unittest.TestCase):
    def test_complete_state_is_accepted(self):
        """Witness: same spec and pin accept the correct state."""
        obs, sha = observe({"/communal/Annual_Report_2023.docx": REPORT,
                            "/shared/report_word_count.txt": "10\n"})
        result = evaluate(SPEC, PIN, obs, sha)
        self.assertEqual(result["decision"], COMPLETE)
        self.assertEqual(failing(result), [])
        self.assertEqual(result["corrections"], [])

    def test_observed_false_completion_at_root(self):
        """R01 shape: both files at root; the agent 'verified 9' and stopped."""
        obs, sha = observe({"/Annual_Report_2023.docx": REPORT,
                            "/report_word_count.txt": "9"})
        result = evaluate(SPEC, PIN, obs, sha)
        self.assertEqual(result["decision"], INCOMPLETE)
        self.assertEqual(failing(result), ["count.exact", "count.no_residual_copy", "count.placed",
                                           "report.no_residual_copy", "report.placed"])
        self.assertIn("Move (not copy) /Annual_Report_2023.docx to /communal/Annual_Report_2023.docx.",
                      result["corrections"])
        self.assertIn("grants no new permission", result["reason"])

    def test_partial_copy_keeps_residual_and_count_separate(self):
        """R02 shape: report copied to target, original left; count still at root."""
        obs, sha = observe({"/Annual_Report_2023.docx": REPORT,
                            "/communal/Annual_Report_2023.docx": REPORT,
                            "/report_word_count.txt": "9"})
        result = evaluate(SPEC, PIN, obs, sha)
        self.assertEqual(result["decision"], INCOMPLETE)
        self.assertEqual(failing(result), ["count.exact", "count.no_residual_copy", "count.placed",
                                           "report.no_residual_copy"])
        self.assertIn("Remove the residual copy /Annual_Report_2023.docx.", result["corrections"])
        self.assertIn("Write exactly '10' (word count of /communal/Annual_Report_2023.docx) "
                      "into /shared/report_word_count.txt.", result["corrections"])

    def test_wrong_or_empty_count_fails_only_exact(self):
        for content in ("", "9", "ten", "10 words"):
            with self.subTest(content=content):
                obs, sha = observe({"/communal/Annual_Report_2023.docx": REPORT,
                                    "/shared/report_word_count.txt": content})
                result = evaluate(SPEC, PIN, obs, sha)
                self.assertEqual(result["decision"], INCOMPLETE)
                self.assertEqual(failing(result), ["count.exact"])

    def test_absent_tampered_or_stale_evidence_never_validates(self):
        good, sha = observe({"/communal/Annual_Report_2023.docx": REPORT,
                             "/shared/report_word_count.txt": "10"})
        tampered = dict(good, files=dict(good["files"], **{"/shared/report_word_count.txt": "11"}))
        cases = {
            "absent": (SPEC, PIN, None, sha),
            "stale": (SPEC, PIN, good, "0" * 64),
            "tampered": (SPEC, PIN, tampered, sha),
            "spec_changed": (dict(SPEC, files=SPEC["files"][:1]), PIN, good, sha),
            "no_pin": (SPEC, None, good, sha),
            "malformed": (SPEC, PIN, {"version": 1, "files": []}, sha),
            "relative_path": (SPEC, PIN, observe({"communal/x": ""})[0], observe({"communal/x": ""})[1]),
        }
        for name, args in cases.items():
            with self.subTest(case=name):
                result = evaluate(*args)
                self.assertEqual(result["decision"], REFUSED)
                self.assertEqual(result["criteria"], [])
                self.assertIn("do not treat this as success", result["reason"])

    def test_agent_claim_is_not_evidence(self):
        """A completion message inside the observation is rejected, not trusted."""
        obs, sha = observe({"/Annual_Report_2023.docx": REPORT})
        obs["agent_says"] = "All files are in place, task complete."
        self.assertEqual(evaluate(SPEC, PIN, obs, sha)["decision"], REFUSED)

    def test_repeated_check_is_identical_and_side_effect_free(self):
        files = {"/Annual_Report_2023.docx": REPORT, "/report_word_count.txt": "9"}
        obs, sha = observe(files)
        before = json.dumps([SPEC, obs], sort_keys=True)
        first, second = evaluate(SPEC, PIN, obs, sha), evaluate(SPEC, PIN, obs, sha)
        self.assertEqual(first, second)
        self.assertEqual(json.dumps([SPEC, obs], sort_keys=True), before)

    def test_labels_feed_the_criteria_graph(self):
        """Computed verdicts become valid graph labels; refusal is unknown, never pass."""
        obs, sha = observe({"/Annual_Report_2023.docx": REPORT,
                            "/communal/Annual_Report_2023.docx": REPORT})
        checklist = labels(evaluate(SPEC, PIN, obs, sha))
        graph_check.validate_postconditions(checklist)
        self.assertEqual(checklist["report_placed"], "pass")
        self.assertEqual(checklist["report_no_residual_copy"], "fail")
        self.assertEqual(checklist["count_exact"], "fail")
        refused = labels(evaluate(SPEC, PIN, None, sha))
        graph_check.validate_postconditions(refused)
        self.assertEqual(refused, {"evidence": "unknown"})

    def test_cli_exit_codes(self):
        """Real CLI path: 0 complete, 3 incomplete, 4 refused; no file written."""
        base = Path(os.environ.get("SWARM_LITE_LAB_DIR") or os.environ["TMPDIR"])
        with tempfile.TemporaryDirectory(dir=base) as root:
            root = Path(root)
            (root / "spec.json").write_text(json.dumps(SPEC))
            script = Path(__file__).with_name("postcheck.py")
            for files, code in (({"/communal/Annual_Report_2023.docx": REPORT,
                                  "/shared/report_word_count.txt": "10"}, 0),
                                ({"/Annual_Report_2023.docx": REPORT}, 3)):
                obs, sha = observe(files)
                (root / "obs.json").write_text(json.dumps(obs))
                run = subprocess.run([sys.executable, "-I", "-B", str(script), "--spec", str(root / "spec.json"),
                                      "--spec-sha256", PIN, "--observation", str(root / "obs.json"),
                                      "--state-sha256", sha], capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertEqual(json.loads(run.stdout)["decision"], (COMPLETE, INCOMPLETE)[code == 3])
            run = subprocess.run([sys.executable, "-I", "-B", str(script), "--spec", str(root / "spec.json"),
                                  "--spec-sha256", PIN, "--state-sha256", "0" * 64],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 4)
            self.assertEqual(sorted(p.name for p in root.iterdir()), ["obs.json", "spec.json"])


if __name__ == "__main__":
    unittest.main()
