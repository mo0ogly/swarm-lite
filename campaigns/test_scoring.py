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


if __name__ == "__main__":
    unittest.main()
