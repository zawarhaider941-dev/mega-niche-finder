"""Trend velocity (clean-room approximation of Exploding Topics style).

Paid method studied: scan many sources, detect early growth patterns,
classify exploding/regular/peaked, project from history. We approximate with
Wikipedia pageviews slope (attention), Hacker News buzz (tech community),
and autocomplete breadth. No projection is claimed; velocity is descriptive.
"""
import math

def _clamp(x, lo=0, hi=100):
    return max(lo, min(hi, x))

def pageview_velocity(series):
    """Slope-based velocity 0-100 from a monthly pageview series, or None."""
    if not isinstance(series, list) or len(series) < 2 or series[0] <= 0:
        return None
    n = len(series)
    xs = list(range(n)); mx = sum(xs) / n; my = sum(series) / n
    denom = sum((x - mx) ** 2 for x in xs)
    if denom == 0 or my == 0:
        return None
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, series)) / denom
    monthly_growth = slope / my  # relative growth per month
    return round(_clamp(50 + monthly_growth * 220), 1)

def trend_velocity(niche, live):
    pv = (live.get("wiki_pageviews") or {}).get("value")
    vel = pageview_velocity(pv)
    hn = (live.get("hn_buzz") or {}).get("value")
    hn = hn if isinstance(hn, dict) else {}
    buzz = None
    if hn:
        buzz = _clamp(math.log10(1 + hn.get("stories", 0)) * 22 +
                      math.log10(1 + hn.get("points", 0)) * 14)
    est = niche["estimates"]["growth"]
    parts, weights = [est], [0.4]
    if vel is not None:
        parts.append(vel); weights.append(0.4)
    if buzz is not None:
        parts.append(buzz); weights.append(0.2)
    score = sum(p * w for p, w in zip(parts, weights)) / sum(weights)
    label = ("exploding" if score >= 72 else "growing" if score >= 56 else
             "regular" if score >= 42 else "cooling/peaked")
    return {"score": round(_clamp(score), 1), "label": label,
            "wiki_velocity": vel, "hn_buzz_score": round(buzz, 1) if buzz is not None else None,
            "basis": "estimate+live: wiki slope, HN buzz, analyst growth"}
