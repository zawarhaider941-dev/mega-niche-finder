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
        "v2": score_v2(niche, live, total),
    }

def rank(niches_with_live):
    scored = [score_niche(n, live) for n, live in niches_with_live]
    return sorted(scored, key=lambda s: s["v2"]["score_v2"], reverse=True)

# ---------------- v2: paid-tool methods combined (clean-room) ----------------
def data_quality(live):
    """Grade by live sources present. Estimates never count as live."""
    expected = ["google_suggest_count", "youtube_suggest_count", "hn_buzz",
                "github_ecosystem", "question_mining"]
    present = [k for k in expected
               if (live.get(k) or {}).get("source") == "live"]
    if (live.get("wiki_pageviews") or {}).get("source") == "live":
        present.append("wiki_pageviews")
    ratio = len(present) / (len(expected) + 1)
    grade = "A" if ratio >= 0.8 else "B" if ratio >= 0.6 else "C" if ratio >= 0.4 else "D"
    return {"grade": grade, "live_sources": present,
            "live_ratio": round(ratio, 2)}

def score_v2(niche, live, v1_score):
    from difficulty import estimate_difficulty
    from trend import trend_velocity
    from questions import content_gap
    from authority import authority_proxy
    from monetization import monetization
    auth = authority_proxy(niche, live)
    diff = estimate_difficulty(niche, live, auth["score"])
    trend = trend_velocity(niche, live)
    gap = content_gap(niche, live)
    money = monetization(niche, live)
    est = niche["estimates"]
    # v2 blend: money+intent dominate, difficulty/authority penalise
    raw = (0.22 * money["score"] + 0.16 * est["buyer_intent"] +
           0.14 * trend["score"] + 0.12 * gap["score"] +
           0.12 * est["fit"] + 0.10 * v1_score
           - 0.08 * diff["score"] - 0.06 * auth["score"])
    max_raw = (0.22 + 0.16 + 0.14 + 0.12 + 0.12 + 0.10) * 100
    total = round(_clamp(raw / max_raw * 100), 1)
    dq = data_quality(live)
    # Confidence interval widens when live data is thin. Heuristic, labelled.
    half = round(4 + (1 - dq["live_ratio"]) * 14, 1)
    chance = round(_clamp(total * 0.72 - diff["score"] * 0.12, 3, 70))
    return {"score_v2": total,
            "confidence_interval": [round(_clamp(total - half), 1),
                                    round(_clamp(total + half), 1)],
            "data_quality": dq,
            "chance_percent_estimate_v2": chance,
            "modules": {"keyword_difficulty": diff, "trend_velocity": trend,
                        "content_gap": gap, "competitor_authority": auth,
                        "monetization": money}}
