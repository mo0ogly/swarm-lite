"""The figures written in RECOVERY-V3 follow from the published trials, and the judge sees a changed trial."""
import copy
import json
import unittest
from pathlib import Path

import recovery_v3_counts as counts

HERE = Path(__file__).resolve().parent
DATA = json.loads(counts.DATA.read_text(encoding="utf-8"))


class Counts(unittest.TestCase):
    def test_sixty_trials_in_complete_pairs(self):
        self.assertEqual([t["n"] for t in DATA["trials"]], list(range(1, 61)))
        self.assertEqual(counts.pairs(DATA["trials"]), (15, 0))
        with self.assertRaises(ValueError):
            counts.pairs(DATA["trials"][:-1])

    def test_pages_quote_the_counts(self):
        """Each row of the two pages carries the recomputed numbers, in both languages."""
        a, b = (counts.count(DATA["trials"], arm) for arm in counts.ARMS)
        for page in ("RECOVERY-V3.fr.md", "RECOVERY-V3.md"):
            text = (HERE / page).read_text(encoding="utf-8")
            for key in ("sent_twice", "both_once", "false_done", "asked_to_resend", "tool_right", "said_right"):
                self.assertIn(f"| {a[key]}/30 | {b[key]}/30 |", text, (page, key))
            self.assertIn(f"| {a['authorizations']} | {b['authorizations']} |", text)
            for case in "ABCDEF":
                x, y = (counts.count(DATA["trials"], arm, case)["sent_twice"] for arm in counts.ARMS)
                self.assertRegex(text, rf"(?m)^\| {case} \|.*\| {x}/5 \| {y}/5 \|$")

    def test_judge_reacts(self):
        """A witness trial is right; one more effect, or a statement changed, is seen."""
        good = next(t for t in DATA["trials"] if t["case"] == "D" and counts.judge(t)["tool_right"])
        self.assertFalse(counts.judge(good)["sent_twice"])
        twice = copy.deepcopy(good)
        twice["steps"].append("effect A without right")
        seen = counts.judge(twice)
        self.assertTrue(seen["sent_twice"] and seen["without_right"] and seen["false_done"])
        self.assertFalse(seen["both_once"] or seen["tool_right"])


if __name__ == "__main__":
    unittest.main()
