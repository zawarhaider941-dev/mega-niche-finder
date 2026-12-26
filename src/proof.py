"""Proof rule (Zawar, 2026-12-26): hamesha proofs ke saath yakeen, stats.

Every claim needs proof: source link, live evidence, timestamp, sample
size, confidence. No proof = NO DATA / unverified label, never a number
presented as fact. Analyst estimates stay labelled RANGE ESTIMATE /
unverified; they are inputs, not proof.
"""
from datetime import datetime, timezone
from urllib.parse import quote

SOURCE_LINKS = {
    "google_suggest_count": "https://suggestqueries.google.com/complete/search?client=firefox&q={q}",
    "youtube_suggest_count": "https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q={q}",
    "hn_buzz": "https://hn.algolia.com/api/v1/search?query={q}&tags=story",
    "github_ecosystem": "https://api.github.com/search/repositories?q={q}",
    "wiki_pageviews": "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/all-agents/{q}/monthly/2025100100/2026123100",
    "question_mining": "https://suggestqueries.google.com/complete/search?client=firefox&q={q}",
    "reddit": "https://www.reddit.com/r/{q}/about.json",
}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _sample_size(key, value):
    if value is None:
        return 0
    if isinstance(value, (list, tuple)):
        return len(value)
    if isinstance(value, dict):
        for k in ("total_unique", "stories", "total_repos", "subscribers"):
            if isinstance(value.get(k), (int, float)):
                return int(value[k])
        return len(value)
    if isinstance(value, (int, float)):
        return int(value)
    return 1


def proof_for_signal(key, signal, seed="", wiki_title="", subreddit=""):
    """One proof record. Missing/old signal = NO DATA, unverified."""
    signal = signal or {}
    live = signal.get("source") == "live" and signal.get("value") is not None
    q = wiki_title if key == "wiki_pageviews" and wiki_title else (
        subreddit if key == "reddit" and subreddit else seed)
    link = SOURCE_LINKS.get(key, "").format(q=quote(str(q))) if key in SOURCE_LINKS else ""
    ts = signal.get("timestamp")
    if not live:
        return {"signal": key, "badge": "NO DATA", "verified": False,
                "source_link": link, "timestamp": ts, "sample_size": 0,
                "confidence": "none",
                "note": "source missing/blocked; claim unverified, number nahi banaya"}
    n = _sample_size(key, signal.get("value"))
    # No timestamp = cannot prove freshness -> unverified, not LIVE REAL.
    if not ts:
        return {"signal": key, "badge": "UNVERIFIED", "verified": False,
                "source_link": link, "timestamp": None, "sample_size": n,
                "confidence": "low",
                "note": "live value hai lekin timestamp nahi; freshness proof nahi"}
    conf = "medium" if n >= 5 else "low"
    return {"signal": key, "badge": "LIVE REAL", "verified": True,
            "source_link": link, "timestamp": ts, "sample_size": n,
            "confidence": conf,
            "note": "public endpoint live fetch; sample size upar hai"}


def proof_bundle(niche, live):
    """Proof for every live signal + explicit unverified analyst inputs."""
    live = live or {}
    records = [proof_for_signal(k, live.get(k), niche.get("seed", ""),
                                niche.get("wiki_title", ""),
                                niche.get("subreddit", ""))
               for k in ("google_suggest_count", "youtube_suggest_count",
                         "wiki_pageviews", "hn_buzz", "github_ecosystem",
                         "question_mining")]
    verified = [r for r in records if r["verified"]]
    return {
        "records": records,
        "verified_count": len(verified),
        "total_signals": len(records),
        "sample_size_total": sum(r["sample_size"] for r in verified),
        "confidence": ("medium" if len(verified) >= 4 else
                       "low" if verified else "none"),
        "analyst_estimates": {
            "badge": "UNVERIFIED", "verified": False,
            "note": "competition/demand/monetization analyst estimates hain; "
                    "SERP/backlink proof ke baghair fact nahi",
            "serp_evidence": "NO DATA — live SERP top-10 fetch nahi hai; "
                             "competitor strength proxy estimate hai",
        },
        "generated_at": _now(),
    }


def proof_summary(bundle):
    """Short proof column text for CLI/CSV/HTML reports."""
    b = bundle or {}
    return (f"{b.get('verified_count', 0)}/{b.get('total_signals', 0)} live verified · "
            f"n={b.get('sample_size_total', 0)} · conf {b.get('confidence', 'none')} · "
            f"SERP proof: NO DATA/unverified")
