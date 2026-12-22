import json
import math
import unittest
from pathlib import Path
from rerun.stats import pool, reproduce, rounds_to_null, severity


def row(i, a=4, n=40, c=8, m=40):
    return dict(id=str(i), treatment_events=a, treatment_total=n,
                control_events=c, control_total=m)


class StatsTest(unittest.TestCase):
    def test_identical_fixed(self):
        r = pool([row(i) for i in range(5)], "iv_fixed_rr")
        self.assertAlmostEqual(r["rr"], 0.5)
        se = math.sqrt((1/4 - 1/40 + 1/8 - 1/40)/5)
        self.assertAlmostEqual(r["lower"], .5 * math.exp(-1.95996398454*se))
        self.assertAlmostEqual(r["upper"], .5 * math.exp(1.95996398454*se))

    def test_identical_random(self):
        rows = [row(i) for i in range(5)]
        self.assertEqual(pool(rows, "iv_fixed_rr"), pool(rows, "iv_dl_rr"))

    def test_heterogeneity(self):
        rows = [row(1, a=2), row(2, a=20), row(3, a=5)]
        self.assertGreater(pool(rows, "iv_dl_rr")["tau2"], 0)

    def test_fail_closed(self):
        for rows, method in [([row(1), row(2)], "MH"),
                             ([row(1, a=0), row(2)], "iv_fixed_rr"),
                             ([row(1), row(1)], "iv_fixed_rr")]:
            with self.assertRaises(ValueError):
                pool(rows, method)

    def test_fixture_and_bad_baseline(self):
        path = Path(__file__).resolve().parents[1] / "examples/synthetic-analysis.json"
        data = json.loads(path.read_text())
        result = reproduce(data)
        self.assertEqual(result["status"], "calculation-only")
        self.assertEqual(result["provisional_severity"], "S1")
        data["published"]["rr"] = "0.90"
        self.assertEqual(reproduce(data)["status"], "cannot-reproduce-baseline")

    def test_changed_trial_set(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "examples/synthetic-analysis.json").read_text())
        data["corrected_trials"][0]["id"] = "different"
        with self.assertRaises(ValueError):
            reproduce(data)

    def test_severity(self):
        base = {"rr": .8, "lower": .6, "upper": .9}
        self.assertEqual(severity(base, {"rr": .9, "lower": .7, "upper": 1.1}), "S1")
        self.assertEqual(severity(base, {"rr": .7, "lower": .5, "upper": .9}), "S2")
        self.assertEqual(severity(base, {"rr": .79, "lower": .6, "upper": .9}), "S3")


class BoundarySensitivityTest(unittest.TestCase):
    """Invented counts. Published values are computed displays, not a real paper."""

    NULL_REST = [(100, 1000, 100, 1000), (50, 500, 50, 500), (80, 800, 80, 800), (60, 600, 60, 600)]

    def analysis(self, before, after, places=2):
        rows, fixed = ([row(i, *cells) for i, cells in enumerate(t)] for t in (before, after))
        base = pool(rows, "iv_fixed_rr")
        return dict(effect="RR", method="iv_fixed_rr", confidence=.95, independent_two_arm=True,
                    published={k: f"{base[k]:.{places}f}" for k in ("rr", "lower", "upper")},
                    reported_trials=rows, corrected_trials=fixed)

    def test_direction_change_hidden_by_rounding_is_disclosed(self):
        data = self.analysis([(100, 1000, 101, 1000), *self.NULL_REST],
                             [(102, 1000, 101, 1000), *self.NULL_REST])
        result = reproduce(data)
        self.assertEqual(data["published"]["rr"], "1.00")
        self.assertEqual(f"{result['corrected']['rr']:.2f}", "1.00")
        self.assertEqual(result["provisional_severity"], "S1")
        self.assertEqual(result["boundary_sensitive"], ["baseline.rr", "corrected.rr"])

    def test_corrected_endpoint_rounding_to_null_is_disclosed(self):
        rest = [(4, 40, 8, 40)] * 4
        result = reproduce(self.analysis([(4, 40, 8, 38), *rest], [(9, 40, 8, 38), *rest]))
        self.assertEqual(f"{result['corrected']['upper']:.2f}", "1.00")
        self.assertEqual(result["boundary_sensitive"], ["corrected.upper"])

    def test_precision_is_taken_from_each_published_value(self):
        data = self.analysis([(100, 1000, 101, 1000), *self.NULL_REST],
                             [(102, 1000, 101, 1000), *self.NULL_REST], places=4)
        self.assertEqual(reproduce(data)["boundary_sensitive"], [])
        # Only the upper limit is shown coarsely, so only it can hide the null.
        data["published"].update(upper="1", significant=False)
        self.assertEqual(reproduce(data)["boundary_sensitive"], ["baseline.upper", "corrected.upper"])

    def test_clear_change_is_not_marked(self):
        path = Path(__file__).resolve().parents[1] / "examples/synthetic-analysis.json"
        result = reproduce(json.loads(path.read_text()))
        self.assertEqual(result["provisional_severity"], "S1")
        self.assertEqual(result["boundary_sensitive"], [])

    def test_unchanged_table_is_not_marked(self):
        table = [(100, 1000, 101, 1000), *self.NULL_REST]
        self.assertEqual(reproduce(self.analysis(table, table))["boundary_sensitive"], [])

    def test_exact_half_unit_counts_as_rounding_to_null(self):
        for value, expected in ((1.005, True), (.995, True), (1.0051, False), (.9949, False)):
            self.assertIs(rounds_to_null(value, "0.50"), expected)


if __name__ == "__main__":
    unittest.main()
