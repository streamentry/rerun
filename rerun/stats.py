"""Narrow, dependency-free log RR pooling. Fail closed on unsupported inputs."""
import math
from decimal import Decimal, InvalidOperation
from statistics import NormalDist
from .mh import mh_rr

SUPPORTED = {"iv_fixed_rr", "iv_dl_rr", "mh_fixed_rr"}
CELLS = ("treatment_events", "treatment_total", "control_events", "control_total")


def _effect(row):
    if any(type(row.get(k)) is not int for k in CELLS):
        raise ValueError("All four cells must be integers")
    a, n, c, m = (row[k] for k in CELLS)
    if not (0 < a < n and 0 < c < m):
        raise ValueError("Unsupported zero cell or invalid count")
    return math.log(a / n) - math.log(c / m), 1 / a - 1 / n + 1 / c - 1 / m


def pool(rows, method, confidence=0.95):
    if method not in SUPPORTED:
        raise ValueError("Unsupported estimator; do not substitute")
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
        raise ValueError("Invalid confidence level")
    ids = [r.get("id") for r in rows]
    if len(rows) < 2 or any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("Require >=2 unique, nonempty trial IDs")
    if method == "mh_fixed_rr":
        return mh_rr(rows, confidence)
    ev = [_effect(r) for r in rows]
    w = [1 / v for _, v in ev]
    total = math.fsum(w)
    mean = math.fsum(x * wi for (x, _), wi in zip(ev, w)) / total
    q = math.fsum(wi * (x - mean) ** 2 for (x, _), wi in zip(ev, w))
    tau2 = 0.0
    if method == "iv_dl_rr":
        denom = total - math.fsum(wi * wi for wi in w) / total
        if denom <= 0:
            raise ValueError("Degenerate DL variance")
        tau2 = max(0.0, (q - len(rows) + 1) / denom)
        w = [1 / (v + tau2) for _, v in ev]
        total = math.fsum(w)
        mean = math.fsum(x * wi for (x, _), wi in zip(ev, w)) / total
    se = math.sqrt(1 / total)
    z = NormalDist().inv_cdf((1 + confidence) / 2)
    return {"rr": math.exp(mean), "lower": math.exp(mean - z * se),
            "upper": math.exp(mean + z * se), "tau2": tau2, "k": len(rows)}


def _published(shown):
    """Return the displayed value and half of its last displayed unit."""
    if not isinstance(shown, str):
        raise ValueError("Published estimates must be decimal strings preserving precision")
    try:
        d = Decimal(shown)
    except InvalidOperation as e:
        raise ValueError("Invalid published decimal") from e
    if not d.is_finite() or d <= 0 or d.as_tuple().exponent > 0:
        raise ValueError("Invalid published estimate")
    return d, Decimal(1).scaleb(d.as_tuple().exponent) / 2


def _matches(value, shown):
    d, half = _published(shown)
    return abs(Decimal(str(value)) - d) < half


def rounds_to_null(value, shown):
    """True if value cannot be told apart from RR 1 at the precision of shown."""
    return abs(Decimal(str(value)) - 1) <= _published(shown)[1]


def boundary_sensitive(before, after, published):
    """Name the values whose side of the null is hidden by published rounding.

    Severity compares unrounded values. When any value named here is involved,
    the direction or significance needs owner review and is not a robust change.
    """
    if before == after:
        return []
    return [f"{label}.{k}" for label, result in (("baseline", before), ("corrected", after))
            for k in ("rr", "lower", "upper") if rounds_to_null(result[k], published[k])]


def significant(result):
    return result["lower"] > 1 or result["upper"] < 1


def severity(before, after):
    direction_changed = (before["rr"] - 1) * (after["rr"] - 1) < 0
    if direction_changed or significant(before) != significant(after):
        return "S1"
    if abs(after["rr"] / before["rr"] - 1) > 0.1:
        return "S2"
    return "S3"


def reproduce(data):
    if data.get("effect") != "RR":
        raise ValueError("Only RR supported")
    rows = data["reported_trials"]
    fixed = data["corrected_trials"]
    if {r["id"] for r in rows} != {r["id"] for r in fixed}:
        raise ValueError("The trial set must not change")
    if data.get("independent_two_arm") is not True:
        raise ValueError("Independent two-arm trial structure must be explicitly established")
    method, level = data["method"], data["confidence"]
    if method == "mh_fixed_rr" and data.get("continuity_correction") != "none":
        raise ValueError("MH requires explicitly documented absence of continuity correction")
    before = pool(rows, method, level)
    reported = data["published"]
    matches = all(_matches(before[k], reported[k]) for k in ("rr", "lower", "upper"))
    if not matches:
        return {"status": "cannot-reproduce-baseline", "calculated": before}
    sig = reported.get("significant")
    if sig is not None and (type(sig) is not bool or sig != significant(before)):
        return {"status": "cannot-reproduce-baseline", "reason": "published significance disagrees", "calculated": before}
    if sig is None and (Decimal(reported["lower"]) == 1 or Decimal(reported["upper"]) == 1):
        return {"status": "cannot-reproduce-baseline", "reason": "published significance ambiguous at null", "calculated": before}
    after = pool(fixed, method, level)
    return {"status": "calculation-only", "baseline": before, "corrected": after,
            "provisional_severity": severity(before, after),
            "boundary_sensitive": boundary_sensitive(before, after, reported),
            "warning": "Numerical reproduction is not a verified extraction finding."}
