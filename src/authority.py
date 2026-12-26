"""Competitor authority proxy (Similarweb/SpyFu/Moz style, clean-room).

Paid method studied: Similarweb estimates traffic from panels; SpyFu tracks
competitor keywords/ads; Moz Domain Authority predicts ranking strength from
link graph. We have none of that data. Proxy: GitHub ecosystem size for the
seed (repos + stars, live public API) + analyst competition estimate +
optional directory presence declared in niches.json. Labelled estimate.
"""
import math

def _clamp(x, lo=0, hi=100):
    return max(lo, min(hi, x))

def authority_proxy(niche, live):
    gh = (live.get("github_ecosystem") or {}).get("value")
    gh = gh if isinstance(gh, dict) else {}
    gh_score = None
    if gh:
        gh_score = _clamp(math.log10(1 + gh.get("total_repos", 0)) * 16 +
                          math.log10(1 + gh.get("top_stars", 0)) * 13)
    dirs = niche.get("directories") or []
    dir_score = min(100, len(dirs) * 20) if dirs else None
    parts, weights = [niche["estimates"]["competition"]], [0.5]
    if gh_score is not None:
        parts.append(gh_score); weights.append(0.35)
    if dir_score is not None:
        parts.append(dir_score); weights.append(0.15)
    score = sum(p * w for p, w in zip(parts, weights)) / sum(weights)
    return {"score": round(_clamp(score), 1),
            "github_repos": gh.get("total_repos"), "github_top_stars": gh.get("top_stars"),
            "directories_declared": dirs,
            "basis": "estimate: competition + GitHub ecosystem + declared directories"}
