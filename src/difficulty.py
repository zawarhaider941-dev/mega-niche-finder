"""Keyword difficulty estimator (clean-room approximation).

Paid method studied: Ahrefs KD = referring domains of top-10 pages (log scale);
SEMrush KD% = median referring domains + authority + SERP features; Moz =
Page/Domain Authority of page one weighted by expected CTR. All three infer
difficulty from strength of current competitors, not from the keyword itself.

We have no backlink index. Proxy used here, labelled ESTIMATE: analyst
competition estimate + autocomplete saturation (suggest breadth) + competitor
authority proxy (GitHub ecosystem size) + seed generality (fewer words =
broader = harder). This is NOT Ahrefs/SEMrush/Moz data and will disagree
with them; it ranks niches relative to each other only.
"""
import math

def _clamp(x, lo=0, hi=100):
    return max(lo, min(hi, x))

def estimate_difficulty(niche, live, authority_score=None):
    est = niche["estimates"]
    gs = (live.get("google_suggest_count") or {}).get("value")
    ys = (live.get("youtube_suggest_count") or {}).get("value")
    saturation = None
    if gs is not None or ys is not None:
        saturation = _clamp(((gs or 0) + (ys or 0)) / 20 * 100)
    words = len(niche["seed"].split())
    generality = _clamp(100 - (words - 1) * 22)  # 1 word=100, 4 words=34
    parts, weights = [], []
    parts.append(est["competition"]); weights.append(0.45)
    if saturation is not None:
        parts.append(saturation); weights.append(0.20)
    if authority_score is not None:
        parts.append(authority_score); weights.append(0.20)
    parts.append(generality); weights.append(0.15)
    score = sum(p * w for p, w in zip(parts, weights)) / sum(weights)
    band = ("very easy" if score < 20 else "easy" if score < 35 else
            "possible" if score < 55 else "difficult" if score < 75 else "hard")
    return {"score": round(_clamp(score), 1), "band": band,
            "basis": "estimate: competition + suggest saturation + authority proxy + seed generality",
            "live_inputs": saturation is not None}
