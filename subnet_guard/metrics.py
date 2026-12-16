"""Fairness / concentration metrics for an epoch result."""
from __future__ import annotations


def gini(values) -> float:
    xs = sorted(max(0.0, v) for v in values)
    n = len(xs)
    if n == 0 or sum(xs) == 0:
        return 0.0
    cum = sum((i + 1) * x for i, x in enumerate(xs))
    return round((2 * cum) / (n * sum(xs)) - (n + 1) / n, 6)


def top_share(values, k=5) -> float:
    xs = sorted(values, reverse=True)
    total = sum(xs)
    return round(sum(xs[:k]) / total, 6) if total else 0.0


def quality_correlation(miners, incentive) -> float:
    """Pearson correlation between true quality and incentive share.

    A healthy subnet pays for quality: correlation near 1.  Attacks that
    decouple pay from quality drag it down -- a one-number health check.
    """
    xs = [m.quality for m in miners]
    ys = [incentive.get(m.uid, 0.0) for m in miners]
    n = len(xs)
    if n < 2:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs)
           * sum((y - my) ** 2 for y in ys)) ** 0.5
    return round(num / den, 6) if den else 0.0


def summarise(miners, result) -> dict:
    inc = result.incentive
    honest = [m for m in miners if m.strategy == "honest"]
    return {
        "miners": len(miners),
        "gini_incentive": gini(inc.values()),
        "top5_share": top_share(inc.values(), 5),
        "quality_correlation": quality_correlation(miners, inc),
        "honest_share": round(sum(inc.get(m.uid, 0.0) for m in honest), 6),
        "mean_vtrust": round(
            sum(result.vtrust.values()) / max(1, len(result.vtrust)), 6),
    }
