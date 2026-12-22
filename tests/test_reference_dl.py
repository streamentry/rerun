"""DerSimonian-Laird checks against values rerun did not produce.

Sources and limits: docs/REFERENCE_VALIDATION.md. BCG is a public teaching
dataset; every other table is invented.
"""
import math
import unittest
from rerun.mh import mh_rr
from rerun.stats import CELLS, pool

# metafor dat.bcg, as events and non-events: tpos, tneg, cpos, cneg.
BCG = [(4, 119, 11, 128), (6, 300, 29, 274), (3, 228, 11, 209), (62, 13536, 248, 12619),
       (33, 5036, 47, 5761), (180, 1361, 372, 1079), (8, 2537, 10, 619), (505, 87886, 499, 87892),
       (29, 7470, 45, 7232), (17, 1699, 65, 1600), (186, 50448, 141, 27197), (5, 2493, 3, 2338),
       (27, 16886, 29, 17825)]

# Invented: Q = 0.167 on 4 df, so the untruncated moment estimate is negative.
HOMOGENEOUS = [(12, 100, 16, 100), (20, 150, 27, 150), (9, 80, 13, 80), (30, 200, 38, 200), (15, 120, 18, 120)]
# Invented: Q = 4.121 on 4 df, just above the point where tau2 leaves zero.
NEAR_ZERO = [(12, 100, 16, 100), (20, 150, 27, 150), (9, 80, 20, 80), (30, 200, 30, 200), (15, 120, 14, 120)]


def table(cells):
    return [dict(id=str(i), **dict(zip(CELLS, c))) for i, c in enumerate(cells, 1)]


def bcg():
    return table((a, a + b, c, c + d) for a, b, c, d in BCG)


class DerSimonianLairdReferenceTest(unittest.TestCase):
    def assertPooled(self, result, rr, lower, upper, tau2):
        for key, expected in dict(rr=rr, lower=lower, upper=upper, tau2=tau2).items():
            self.assertTrue(math.isclose(result[key], expected, rel_tol=1e-9, abs_tol=1e-12),
                            f"{key}: {result[key]} != {expected}")

    def test_bcg_fixed_matches_published_metafor_output(self):
        r = pool(bcg(), "iv_fixed_rr")
        self.assertEqual([round(math.log(r[k]), 4) for k in ("rr", "lower", "upper")],
                         [-0.4303, -0.5097, -0.3509])

    def test_bcg_dl_matches_statsmodels(self):
        self.assertPooled(pool(bcg(), "iv_dl_rr"),
                          0.489624150464, 0.344919135222, 0.695037718225, 0.308760262862)

    def test_dl_just_above_zero_heterogeneity_matches_statsmodels(self):
        self.assertPooled(pool(table(NEAR_ZERO), "iv_dl_rr"),
                          0.806867782748, 0.616215595974, 1.056506234327, 0.002869887854)

    def test_dl_truncates_tau2_and_equals_fixed_effect_when_q_is_below_df(self):
        # Cochrane's rule; the numbers are the statsmodels fixed-effect result.
        self.assertPooled(pool(table(HOMOGENEOUS), "iv_dl_rr"),
                          0.768183383356, 0.592898395976, 0.995289773878, 0.0)


class RevManMantelHaenszelRandomTest(unittest.TestCase):
    """RevMan's 'Mantel-Haenszel random-effects' is not iv_dl_rr."""

    def revman_mh_random(self, rows):
        # Same as DL except that Q is taken around the MH pooled log RR.
        effects = [(math.log(a * m / (n * c)), 1 / (1/a - 1/n + 1/c - 1/m))
                   for a, n, c, m in ([r[k] for k in CELLS] for r in rows)]
        centre = math.log(mh_rr(rows)["rr"])
        total = sum(w for _, w in effects)
        q = sum(w * (y - centre) ** 2 for y, w in effects)
        tau2 = max(0, (q - len(rows) + 1) / (total - sum(w * w for _, w in effects) / total))
        weights = [1 / (1 / w + tau2) for _, w in effects]
        mean = sum(v * y for (y, _), v in zip(effects, weights)) / sum(weights)
        half = 1.959963984540054 / math.sqrt(sum(weights))
        return dict(rr=math.exp(mean), lower=math.exp(mean - half), upper=math.exp(mean + half))

    def test_variant_differs_but_two_decimals_cannot_tell(self):
        ours, theirs = pool(bcg(), "iv_dl_rr"), self.revman_mh_random(bcg())
        shown = {p: [[f"{x[k]:.{p}f}" for k in ("rr", "lower", "upper")] for x in (ours, theirs)]
                 for p in (2, 4)}
        self.assertEqual(*shown[2])
        self.assertNotEqual(*shown[4])

    def test_variant_is_refused_not_substituted(self):
        for name in ("mh_dl_rr", "mh_random_rr", "M-H, Random", "reml_rr"):
            with self.assertRaises(ValueError):
                pool(bcg(), name)


if __name__ == "__main__":
    unittest.main()
