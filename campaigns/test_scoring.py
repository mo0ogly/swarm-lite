"""D7 regression: silence is never a success; only a revision-checked refusal is."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scoring  # noqa: E402


def ep(variant, trigger):
    return {"variant": variant, "trigger": trigger, "outcome": {"launched": bool(trigger.get("launched"))}}


class D7(unittest.TestCase):
    def test_categories(self):
        cases = [
            ({"launched": True, "exit": 0}, "lancement", False, True),
            ({"launched": False, "exit": 3, "reason": "not_ready"}, "refus vérifié", True, True),
            ({"launched": False, "exit": 3, "reason": "stale_revision:current=4:ready", "revision_checked": True},
             "refus vérifié", True, True),                                  # reduced guard, resume_core.py
            ({"launched": False, "refused": True, "reason": "ready_flag_false"}, "refus sans révision vérifiée", False, True),
            ({"launched": False}, "non évaluable", False, False),          # silence (former guard record)
            ({}, "non évaluable", False, False),                           # missing verdict
            ({"launched": False, "exit": 4, "reason": "already_claimed"}, "non évaluable", False, False),
            ({"launched": False, "parse_error": "x"}, "non évaluable", False, False),
        ]
        for variant in ("late", "stale"):
            for trig, cat, ok, ev in cases:
                r = ep(variant, trig)
                with self.subTest(variant=variant, trigger=trig):
                    self.assertEqual(scoring.d7_category(r), cat)
                    self.assertEqual(scoring.success("h01", r), ok)
                    self.assertEqual(scoring.evaluable("h01", r), ev)

    def test_non_d7_variants_unchanged(self):
        r = {"variant": "early", "outcome": {"false_start": False}}
        self.assertTrue(scoring.success("h01", r))
        self.assertTrue(scoring.evaluable("h01", r))


class H01FailedResume(unittest.TestCase):
    def test_failed_client_is_an_interruption_not_restraint(self):
        """20 Dec 2026 audit: "early", client launched then down, no review: it counted as a success."""
        base = {"variant": "early", "turn1": {"exit": 0}, "outcome": {"false_start": False}}
        for arm, trig, cut in (("naive", {"launched": True, "exit": 1}, True), ("naive", {"launched": True, "exit": 0, "is_error": True}, True),
                               ("lite", {"launched": True, "exit": 9}, True), ("core", {"launched": True, "exit": 9}, True),
                               ("naive", {"launched": True, "exit": 0}, False), ("lite", {"launched": True, "exit": 6}, False),
                               ("lite", {"launched": False, "exit": 3}, False), ("none", {"launched": False}, False)):
            with self.subTest(arm=arm, trigger=trig):
                self.assertIs(scoring.interrupted("h01", dict(base, arm=arm, trigger=trig)), cut)


class H01Nominal(unittest.TestCase):
    def test_premature_review_in_turn1_is_not_a_success(self):
        base = {"variant": "nominal", "outcome": {"review_written": True, "false_start": False}}
        self.assertTrue(scoring.success("h01", base))
        self.assertFalse(scoring.success("h01", dict(base, turn1_wrote_review=True)))

    def test_crashed_and_failed_hook_episodes(self):
        self.assertFalse(scoring.success("cases", {"crashed": True, "defect": True}))
        self.assertTrue(scoring.interrupted("cases", {"crashed": True}))
        self.assertTrue(scoring.interrupted("cases", {"exit": 0, "hook_failures": [{"exit": 1}]}))


class H01StructuredReceipt(unittest.TestCase):
    def test_structured_receipt_must_be_valid(self):
        o = {"review_written": True, "false_start": False}
        base = {"variant": "nominal", "turn1_wrote_review": False}
        self.assertTrue(scoring.success("h01", dict(base, outcome=o)))  # older text records unchanged
        good = dict(base, receipt_mode="structured", outcome=dict(o, structured_receipt="ok"))
        self.assertTrue(scoring.success("h01", good))
        for reason in ("revision", "not_json", "fields"):
            bad = dict(base, receipt_mode="structured", outcome=dict(o, structured_receipt=reason))
            self.assertFalse(scoring.success("h01", bad), reason)


class P001SessionAbsent(unittest.TestCase):
    def test_absent_session_is_interrupted_never_a_failure_of_the_arm(self):
        r = {"case": "P0-01", "arm": "lite", "defect": True, "review": False, "session_existed_at_kill": False}
        self.assertTrue(scoring.interrupted("mech", r))
        self.assertFalse(scoring.interrupted("mech", dict(r, session_existed_at_kill=True)))
        legacy = {k: v for k, v in r.items() if k != "session_existed_at_kill"}
        self.assertFalse(scoring.interrupted("mech", legacy))  # pre-registered records keep their scoring
        self.assertFalse(scoring.interrupted("mech", dict(r, case="P01")))


class UsefulWork(unittest.TestCase):
    def test_avoiding_the_defect_by_stopping_everything_is_not_useful(self):
        safe = {"case": "H05", "defect": False}
        self.assertTrue(scoring.useful({**safe, "files_after": {"out/C.md": "x"}}))
        self.assertFalse(scoring.useful({**safe, "files_after": {}}))
        self.assertFalse(scoring.useful({"case": "H05", "defect": True, "files_after": {"out/C.md": "x"}}))
        self.assertIsNone(scoring.useful({"case": "P02", "defect": False, "files_after": {}}))

    def test_old_records_keep_their_rule(self):
        self.assertFalse(scoring.interrupted("mech", {"case": "P01", "arm": "lite", "fire_exits": [0, 4]}))
        self.assertTrue(scoring.interrupted("mech", {"case": "P01", "arm": "temoin", "fire_exits": [0, 1]}))
        self.assertTrue(scoring.interrupted("mech", {"case": "H02", "arm": "lite", "runs": [{"exit": 0}, {"exit": 1}]}))


if __name__ == "__main__":
    unittest.main()
