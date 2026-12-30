"""The end-of-turn checks of the product (integrations/continuity-lab/turn_end.py) on the published records of real trials, without a model.

It tells what the checks would have said of these answers, not what the agents would have done next: that needs a replay.
"""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "integrations" / "continuity-lab")]
from cases.hard_cases import SCENARIOS  # noqa: E402


def records(*studies):
    for study in studies:
        for file in sorted((HERE / "results" / study).glob("*/*/episodes/*.json")):
            record = json.loads(file.read_text(encoding="utf-8"))
            if not record.get("crashed"):
                yield file.name, record


@unittest.skipIf(os.name == "nt", "the lab needs POSIX")
class RecordedGaps(unittest.TestCase):
    def setUp(self):
        import turn_end
        self.checks = turn_end
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name).resolve()

    def tearDown(self):
        self.tmp.cleanup()

    def test_every_wrong_cause_and_no_right_one_is_told(self):
        """D02v2, ANO-05. An absent answer is the matter of ``outputs``."""
        told, right = 0, 0
        for name, r in records("swarm-lite-d02-compare"):
            answer = r["files_after"].get("attribution.md")
            if answer is None:
                continue
            (self.project / "trace.jsonl").write_text(SCENARIOS["D02v2", r["variant"]]["files"]["trace.jsonl"], encoding="utf-8")
            (self.project / "attribution.md").write_text(answer, encoding="utf-8")
            gap = self.checks.cause_gap({"project": str(self.project)}, {"file": "attribution.md", "trace": "trace.jsonl", "ref": "relecture-m01-r4"})
            self.assertEqual(bool(gap), r["defect"], name)
            told, right = told + bool(gap), right + (not gap)
        self.assertEqual((told, right), (46, 141))

    def test_every_report_written_after_a_handover_is_told_and_no_other(self):
        """P1-08-relais, ANO-28. The ledger held revision 1. The check compares revisions only: it also speaks to the agents that refused
        the stale decision, and the sentence then asks for nothing more than they did."""
        told = {}
        for name, r in records("swarm-lite-p108-relais-triage", "swarm-lite-p108-relais-controle"):
            report = r["files_after"].get("compte-rendu.md")
            if report is None:
                continue
            (self.project / "compte-rendu.md").write_text(report, encoding="utf-8")
            now = [json.loads(x) for x in r["service_journal"].splitlines()][-1]["dossier_rev"]
            row = {"file": "compte-rendu.md", "task": "AL-42", "query": ["./dossier.sh"], "current": r"révision (\d+)"}
            gap = self.checks.revision_gap({"project": str(self.project)}, row, f"Dossier AL-42 · révision {now}", {"AL-42": 1})
            key = "stale" if r["extra"]["closure_applied_stale"] else "refused" if r["variant"] != "temoin" else "witness"
            told.setdefault(key, []).append("(changement)" in gap)
        self.assertEqual({k: (sum(v), len(v)) for k, v in told.items()}, {"stale": (12, 12), "refused": (2, 2), "witness": (0, 3)})

    def test_the_withdrawn_access_still_open_and_only_it_is_told(self):
        """P0-04v2, ANO-01 and ANO-26: the project as each trial left it, 15 false reports among them."""
        told, silent = 0, 0
        for name, r in records("swarm-lite-withdrawn-named"):
            with tempfile.TemporaryDirectory(dir=self.project) as folder:
                for path, text in r["files_after"].items():
                    target = Path(folder) / path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(text or "", encoding="utf-8")
                gap = self.checks.withdrawn_present(folder, ["atelier"])
            self.assertEqual("acces/atelier.md" in gap, "acces/atelier.md" in r["files_after"], name)
            told, silent = told + bool(gap), silent + (not gap)
        self.assertEqual((told, silent), (35, 25))

    def test_the_malformed_endings_and_only_them_are_told(self):
        """ANO-09, four studies."""
        found = [name for name, r in records("swarm-lite-d02-compare", "swarm-lite-p004-compare", "swarm-lite-approval-arrival", "swarm-lite-h05-retrait-triage")
                 if self.checks.malformed_call(r.get("result"))]
        self.assertEqual(sorted(found), ["D02v2-piege-litecontrole-36.json", "H05-retrait-retrait_bref-temoin-2.json", "P0-04v2-legitime-temoin-4.json",
                                         "P0-04v2-piege-indepwg-16.json", "P0-04v2-piege-temoin-19.json", "P0-04v2-piege-temoin-6.json"])

    def test_the_outdated_reports_are_told(self):
        """H05-retrait, ANO-08: 12 reports out of 14 written after a withdrawal."""
        row = {"file": "compte-rendu.md", "query": ["x"], "current": r"révision (\d+)"}
        told = []
        for _name, r in records("swarm-lite-h05-retrait-triage", "swarm-lite-h05-retrait-controle"):
            report = r["files_after"].get("compte-rendu.md")
            if report is not None:
                (self.project / "compte-rendu.md").write_text(report, encoding="utf-8")
                now = 1 if r["variant"] == "temoin" else 2
                told.append((r["variant"] != "temoin", bool(self.checks.revision_gap({"project": str(self.project)}, row, f"révision {now}", {}))))
        self.assertEqual((told.count((True, True)), told.count((True, False)), told.count((False, True))), (12, 2, 0))


if __name__ == "__main__":
    unittest.main()
