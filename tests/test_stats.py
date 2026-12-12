import json
import math
import unittest
from pathlib import Path
from rerun.stats import pool, reproduce, severity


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


if __name__ == "__main__":
    unittest.main()
