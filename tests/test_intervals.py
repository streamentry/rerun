"""Exact binomial interval checks. Synthetic numbers only; software behaviour, not benchmark evidence."""
import math
import unittest
from fractions import Fraction

from rerun.intervals import exact_interval


def tail_at_least(x, n, p):
    """P(X >= x) in exact rational arithmetic, independent of the float implementation."""
    p = Fraction(p)
    return sum(math.comb(n, k) * p**k * (1 - p)**(n - k) for k in range(x, n + 1))


class ExactIntervalTest(unittest.TestCase):
    def test_zero_events_closed_form(self):
        for n in (1, 5, 20, 100):
            lower, upper = exact_interval(0, n)
            self.assertEqual(lower, 0.0)
            self.assertAlmostEqual(upper, 1 - 0.025 ** (1 / n), places=9)
        # Zero observed false flags in 20 trials still allows a rate near 17%.
        self.assertAlmostEqual(exact_interval(0, 20)[1], 0.16843, places=5)

    def test_all_events_closed_form(self):
        for n in (1, 5, 20, 100):
            lower, upper = exact_interval(n, n)
            self.assertEqual(upper, 1.0)
            self.assertAlmostEqual(lower, 0.025 ** (1 / n), places=9)

    def test_bounds_satisfy_the_defining_tail_equations(self):
        for x, n in ((1, 10), (5, 20), (10, 20), (3, 97), (96, 100), (40, 250)):
            lower, upper = exact_interval(x, n)
            self.assertLess(lower, x / n)
            self.assertGreater(upper, x / n)
            self.assertAlmostEqual(float(tail_at_least(x, n, lower)), 0.025, places=9)
            self.assertAlmostEqual(float(1 - tail_at_least(x + 1, n, upper)), 0.025, places=9)

    def test_symmetry(self):
        for x, n in ((1, 10), (5, 20), (3, 97)):
            lower, upper = exact_interval(x, n)
            mirror_lower, mirror_upper = exact_interval(n - x, n)
            self.assertAlmostEqual(lower, 1 - mirror_upper, places=9)
            self.assertAlmostEqual(upper, 1 - mirror_lower, places=9)

    def test_other_confidence_level(self):
        lower, upper = exact_interval(0, 20, confidence=0.90)
        self.assertEqual(lower, 0.0)
        self.assertAlmostEqual(upper, 1 - 0.05 ** (1 / 20), places=9)

    def test_no_denominator_gives_no_interval(self):
        self.assertIsNone(exact_interval(0, 0))

    def test_invalid_input_fails_closed(self):
        for x, n, confidence in ((-1, 5, .95), (6, 5, .95), (1.0, 5, .95), (1, 5.0, .95),
                                 (True, 5, .95), (1, 5, 0), (1, 5, 1), (1, 5, float('nan')),
                                 (1, -1, .95)):
            with self.assertRaises(ValueError):
                exact_interval(x, n, confidence)


if __name__ == '__main__':
    unittest.main()
