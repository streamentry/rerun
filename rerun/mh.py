"""Mantel-Haenszel common-effect RR, without continuity correction."""
import math
from statistics import NormalDist


def mh_rr(rows, confidence=0.95):
    # The parent pool() validates trial IDs, method, and confidence.
    terms = []
    for row in rows:
        a, n, c, m = (row[k] for k in (
            'treatment_events', 'treatment_total', 'control_events', 'control_total'))
        if any(type(x) is not int for x in (a, n, c, m)):
            raise ValueError('Integer counts required')
        if not (0 < n and 0 < m and 0 <= a <= n and 0 <= c <= m):
            raise ValueError('Invalid counts')
        # Fail closed on double-zero or double-all-event strata: inclusion
        # conventions vary. Single-zero cells need no correction for this method.
        if (a == c == 0) or (a == n and c == m):
            raise ValueError('Unsupported double-zero/double-all-event stratum')
        t = n + m
        terms.append((a*m/t, c*n/t, (n*m*(a+c)-a*c*t)/(t*t)))
    r, s, v = (math.fsum(x[i] for x in terms) for i in range(3))
    if min(r, s, v) <= 0:
        raise ValueError('Degenerate MH risk ratio or variance')
    logrr = math.log(r/s)
    se = math.sqrt(v/(r*s))
    z = NormalDist().inv_cdf((1+confidence)/2)
    return {'rr': r/s, 'lower': math.exp(logrr-z*se),
            'upper': math.exp(logrr+z*se), 'tau2': 0.0, 'k': len(rows)}
