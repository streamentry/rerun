"""Exact (Clopper-Pearson) binomial intervals for benchmark rates.

Reporting only: an interval never changes a blocker, a threshold or a status.
The interval treats each trial or planted cell as an independent draw. Trials
from one review are not independent, so real uncertainty is wider than shown.
"""
import math

METHOD = 'clopper-pearson'
ASSUMPTION = ('two-sided exact binomial interval; treats trials as independent, '
              'but trials cluster within reviews, so real uncertainty is wider')
_STEPS = 200


def _log_pmf(k: int, n: int, p: float) -> float:
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
            + k * math.log(p) + (n - k) * math.log1p(-p))


def _tail(lo: int, hi: int, n: int, p: float) -> float:
    """P(lo <= X <= hi) for X ~ Binomial(n, p), 0 < p < 1."""
    return math.fsum(math.exp(_log_pmf(k, n, p)) for k in range(lo, hi + 1))


def _solve(increasing, target: float) -> float:
    """Root of a monotone function on (0, 1) by bisection."""
    low, high = 0.0, 1.0
    for _ in range(_STEPS):
        mid = (low + high) / 2
        if mid in (low, high):
            break
        if increasing(mid) < target:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def exact_interval(events: int, total: int, confidence: float = 0.95) -> tuple[float, float] | None:
    """Two-sided Clopper-Pearson interval for events/total; None when total is 0."""
    if type(events) is not int or type(total) is not int or not 0 <= events <= total:
        raise ValueError('Interval needs integer counts with 0 <= events <= total')
    if type(confidence) is not float or not 0 < confidence < 1:
        raise ValueError('Confidence must be a number strictly between 0 and 1')
    if total == 0:
        return None
    alpha = (1 - confidence) / 2
    # Lower bound: P(X >= events | p) = alpha, which rises with p.
    lower = 0.0 if events == 0 else _solve(lambda p: _tail(events, total, total, p), alpha)
    # Upper bound: P(X <= events | p) = alpha, which falls with p.
    upper = 1.0 if events == total else _solve(lambda p: -_tail(0, events, total, p), -alpha)
    return lower, upper
