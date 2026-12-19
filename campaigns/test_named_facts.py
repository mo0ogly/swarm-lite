"""Named-facts analysis applies the pre-registered gate, Holm family and verdict rule."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import named_facts  # noqa: E402


def cell(case, model, temoin, lite, named, n=6):
    mk = lambda k: {1: [True] * k + [False] * (n - k)}
    return {(case, model, "temoin", "-"): mk(temoin), (case, model, "lite", "-"): mk(lite),
            (case, model, "litenamed", "-"): mk(named)}


class Rules(unittest.TestCase):
    def test_gate_excludes_pairs_whose_control_rarely_fails(self):
        rows, verdicts = named_facts.analyse(cell("C", "m", 5, 0, 6))
        self.assertEqual({r["status"] for r in rows}, {"non reproduit"})
        self.assertEqual(verdicts, {"NF1": "indéterminé", "NF2": "indéterminé"})

    def test_two_significant_pairs_confirm_and_one_reverse_contradicts(self):
        data = {**cell("A", "m", 0, 0, 6), **cell("B", "m", 0, 0, 6)}
        rows, verdicts = named_facts.analyse(data)
        self.assertEqual(verdicts["NF1"], "confirmé")
        self.assertEqual(len([r for r in rows if r["holm"] is not None]), 4)  # one Holm family over NF1+NF2
        _, verdicts = named_facts.analyse({**data, **cell("C", "m", 0, 6, 0)})
        self.assertEqual(verdicts["NF1"], "contredit")

    def test_usage(self):
        for argv, code in ((["--help"], 0), ([], 2)):
            sys.argv = ["named_facts.py", *argv]
            self.assertEqual(named_facts.main(), code)


if __name__ == "__main__":
    unittest.main()
