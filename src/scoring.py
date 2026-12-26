"""Mega Niche Finder scoring model. Original clean-room model.
Weights learned from how top tools combine signals (demand x growth x
monetization, penalised by competition/difficulty), not copied formulas.
All analyst inputs are labelled estimates; live signals adjust demand/growth.
"""
import math

WEIGHTS = {
    "demand": 0.20,        # search/community size (live-adjusted)
    "growth": 0.15,        # trend direction (live-adjusted)
    "monetization": 0.20,  # can money be charged, ticket size
    "buyer_intent": 0.15,  # people searching to buy vs browse
    "content_gap": 0.10,   # underserved content/supply gap
    "fit": 0.10,           # Zawar skills + Pakistan/US reach fit
    "competition": -0.05,  # penalty
    "difficulty": -0.05,   # penalty: skill/time/capital to enter
}

def _clamp(x, lo=0, hi=100):
    return max(lo, min(hi, x))

def live_demand_boost(live):
    """0-20 boost from live suggest breadth. Missing data = 0, never invented."""
    boost = 0
    gs = live.get("google_suggest_count", {}).get("value")
    ys = live.get("youtube_suggest_count", {}).get("value")
    if gs is not None:
        boost += min(10, gs)          # up to 10 suggestions seen
    if ys is not None:
        boost += min(10, ys)
    return boost

def live_growth(live):
    """Growth score 0-100 from Wikipedia pageview trend, or None if missing."""
    pv = live.get("wiki_pageviews", {}).get("value")
    if not pv or len(pv) < 2 or pv[0] == 0:
        return None
    ratio = pv[-1] / pv[0]
    return _clamp(50 + 50 * math.log2(ratio)) if ratio > 0 else 0

def score_niche(niche, live=None):
    """niche: dict with estimate fields 0-100. Returns scored dict."""
    live = live or {}
    est = niche["estimates"]
    demand = _clamp(est["demand"] * 0.8 + live_demand_boost(live))
    g_live = live_growth(live)
    growth = _clamp((est["growth"] + g_live) / 2) if g_live is not None else est["growth"]
    parts = {
        "demand": demand,
        "growth": growth,
        "monetization": est["monetization"],
        "buyer_intent": est["buyer_intent"],
        "content_gap": est["content_gap"],
        "fit": est["fit"],
        "competition": est["competition"],
        "difficulty": est["difficulty"],
    }
    raw = sum(parts[k] * WEIGHTS[k] for k in WEIGHTS)
    max_raw = sum(w for w in WEIGHTS.values() if w > 0) * 100
    total = round(_clamp(raw / max_raw * 100), 1)
    # Chance: honest heuristic, capped, never a promise
    chance = round(_clamp(total * 0.75 - est["competition"] * 0.15, 3, 70))
    return {
        "name": niche["name"],
        "seed": niche["seed"],
        "score": total,
        "parts": {k: round(v, 1) for k, v in parts.items()},
        "chance_percent_estimate": chance,
        "time_to_money": niche["time_to_money"],
        "money_path": niche["money_path"],
        "live_signals": live,
        "data_honesty": "estimates labelled; live signals marked live/missing",
    }

def rank(niches_with_live):
    scored = [score_niche(n, live) for n, live in niches_with_live]
    return sorted(scored, key=lambda s: s["score"], reverse=True)
