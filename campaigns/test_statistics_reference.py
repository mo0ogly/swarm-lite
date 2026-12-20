"""Statistics checked against independent references: exact rational arithmetic and published worked examples."""
import sys
import unittest
from fractions import Fraction
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aggregate import fisher, wilson  # noqa: E402
from confirm import holm, newcombe  # noqa: E402


def exact(a, n1, c, n0):
    """Two-sided Fisher p by its definition, in rational numbers (no rounding tolerance)."""
    k, total = a + c, comb(n1 + n0, a + c)
    p = [Fraction(comb(n1, x) * comb(n0, k - x), total) if 0 <= k - x <= n0 else Fraction(0) for x in range(n1 + 1)]
    return float(sum(x for x in p if x <= p[a]))


class Reference(unittest.TestCase):
    def test_fisher_equals_the_exact_sum_on_every_table(self):
        for n1 in (1, 2, 3, 5, 6, 8, 10, 15):
            for n0 in (1, 5, 6, 10, 15):
                for a in range(n1 + 1):
                    for c in range(n0 + 1):
                        self.assertAlmostEqual(fisher(a, n1 - a, c, n0 - c), exact(a, n1, c, n0), 9, (a, n1, c, n0))

    def test_newcombe_matches_the_worked_examples_of_the_1998_paper(self):
        for args, want in (((56, 70, 48, 80), (0.0524, 0.3339)), ((9, 10, 3, 10), (0.1705, 0.8090))):
            for got, ref in zip(newcombe(*args), want):
                self.assertAlmostEqual(got, ref, 4)

    def test_holm_and_wilson_bounds(self):
        self.assertEqual([round(x, 3) for x in holm([.01, .04, .03, .005])], [.03, .06, .06, .02])
        self.assertEqual([round(x, 3) for x in (*wilson(0, 10), *wilson(10, 10))], [0.0, .278, .722, 1.0])


if __name__ == "__main__":
    unittest.main()
