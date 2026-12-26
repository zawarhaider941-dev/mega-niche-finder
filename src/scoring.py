"""Mega Niche Finder scoring model. Original clean-room model.
Weights learned from how top tools combine signals (demand x growth x
monetization, penalised by competition/difficulty), not copied formulas.
All analyst inputs are labelled estimates; live signals adjust demand/growth.
"""
import math

# Zawar rule 2026-12-26: competitors jitne kam, site utni jaldi rank.
# Competition is the FIRST filter and the heaviest weight, demand baad mein.
WEIGHTS = {
    "demand": 0.15,
    "growth": 0.10,
    "monetization": 0.18,
    "buyer_intent": 0.12,
    "content_gap": 0.10,
    "fit": 0.10,
    "competition": -0.20,  # heaviest single weight (competitor-first)
    "difficulty": -0.05,
}

# v3 competitor-first model weights (sum of positives = 1.00).
# competitor_opportunity alone outweighs demand+growth combined.
V3_WEIGHTS = {
    "competitor_opportunity": 0.35,  # count/strength + SERP weakness + authority gap + content gap
    "monetization": 0.18,
    "buyer_intent": 0.12,
    "demand": 0.10,
    "fit": 0.10,
    "growth": 0.05,
    "content_gap": 0.05,
    "v1_score": 0.05,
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
    # Chance: honest heuristic, capped, never a promise. Competition-heavy.
    chance = round(_clamp(total * 0.75 - est["competition"] * 0.25, 3, 70))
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
        "v3": score_v3(niche, live, total, parts),
        "proof": __import__("proof").proof_bundle(niche, live),
    }

def rank(niches_with_live):
    scored = [score_niche(n, live) for n, live in niches_with_live]
    return sorted(scored, key=lambda s: s["v3"]["score_v3"], reverse=True)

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


# ---------------- v3: competitor-first (Zawar rule 2026-12-26) ----------------
def competitor_opportunity(niche, live, modules):
    """Competitor count/strength FIRST filter.

    Inputs are labelled estimates/proxies, not live SERP proof (proof.py
    marks SERP evidence NO DATA until a real top-10 fetch exists).
    High score = few/weak competitors = jaldi rank chance.
    """
    est = niche["estimates"]
    kd = modules["keyword_difficulty"]["score"]
    auth = modules["competitor_authority"]["score"]
    gap = modules["content_gap"]["score"]
    words = len(niche["seed"].split())
    generality = _clamp(100 - (words - 1) * 22)  # broad seed = more competitors
    gs = (live.get("google_suggest_count") or {}).get("value")
    ys = (live.get("youtube_suggest_count") or {}).get("value")
    saturation = (_clamp(((gs or 0) + (ys or 0)) / 20 * 100)
                  if (gs is not None or ys is not None) else None)
    # Competitor pressure: count/strength estimate dominates.
    parts = [(est["competition"], 0.35), (kd, 0.25), (auth, 0.20),
             (generality, 0.10)]
    if saturation is not None:
        parts.append((saturation, 0.10))
    pressure = sum(v * w for v, w in parts) / sum(w for _, w in parts)
    serp_weakness = 100 - (0.50 * kd + 0.30 * auth + 0.20 * est["competition"])
    authority_gap = 100 - auth  # incumbents weak = gap to enter
    opportunity = (0.40 * (100 - pressure) + 0.25 * serp_weakness +
                   0.20 * authority_gap + 0.15 * gap)
    return {
        "score": round(_clamp(opportunity), 1),
        "competitor_pressure": round(_clamp(pressure), 1),
        "serp_weakness": round(_clamp(serp_weakness), 1),
        "authority_gap": round(_clamp(authority_gap), 1),
        "content_gap": round(gap, 1),
        "saturation_live": (round(saturation, 1) if saturation is not None else None),
        "basis": "RANGE ESTIMATE/unverified: competition estimate + KD proxy + "
                 "authority proxy + seed generality + live suggest saturation; "
                 "live SERP top-10 proof NO DATA",
    }

def score_v3(niche, live, v1_score, parts=None):
    """Competitor-first ranking. Hard gate: crowded niche cannot win on
    demand/money alone, chahe demand kitni bhi ho."""
    v2 = score_v2(niche, live, v1_score)
    m = v2["modules"]
    comp = competitor_opportunity(niche, live, m)
    est = niche["estimates"]
    demand = (parts or {}).get("demand", est["demand"])
    growth = (parts or {}).get("growth", est["growth"])
    raw = (V3_WEIGHTS["competitor_opportunity"] * comp["score"] +
           V3_WEIGHTS["monetization"] * m["monetization"]["score"] +
           V3_WEIGHTS["buyer_intent"] * est["buyer_intent"] +
           V3_WEIGHTS["demand"] * demand +
           V3_WEIGHTS["fit"] * est["fit"] +
           V3_WEIGHTS["growth"] * growth +
           V3_WEIGHTS["content_gap"] * m["content_gap"]["score"] +
           V3_WEIGHTS["v1_score"] * v1_score)
    total = _clamp(raw)  # weights sum to 1.00, inputs 0-100
    pressure = comp["competitor_pressure"]
    gate, cap = "pass", 100
    if pressure >= 85:
        gate, cap = "blocked: competitors bohat zyada/mazboot", 45
    elif pressure >= 75:
        gate, cap = "capped: competition high, sirf test", 58
    elif pressure >= 65:
        gate, cap = "capped: competition medium-high", 68
    total = round(min(total, cap), 1)
    dq = v2["data_quality"]
    half = round(4 + (1 - dq["live_ratio"]) * 14, 1)
    chance = round(_clamp(total * 0.72 - pressure * 0.18, 3, 70))
    verdict = ("GO" if total >= 62 and pressure < 65 else
               "TEST" if total >= 48 and pressure < 85 else "AVOID")
    return {"score_v3": total,
            "confidence_interval": [round(_clamp(total - half), 1),
                                    round(_clamp(total + half), 1)],
            "chance_percent_estimate_v3": chance,
            "verdict": verdict,
            "competitor_gate": gate,
            "competitor": comp,
            "weights": V3_WEIGHTS,
            "basis": "competitor-first v3; estimates unverified, proof bundle alag hai"}
