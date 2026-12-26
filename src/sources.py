"""Free no-key live signal sources. Graceful fallback, honest labelling.
Methods reverse-engineered from public tools (see research-tools.md):
- Suggest APIs (AnswerThePublic/Google): query expansion count = demand breadth
- Wikipedia Pageviews (Exploding Topics style): topic attention trend
- Hacker News Algolia (Product Hunt style): tech/community buzz
- Reddit public JSON (SubredditStats style): community size/activity
No ToS-violating scraping: official/public endpoints only, low rate, cached by caller.
"""
import json, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timezone

def _ts():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

UA = {"User-Agent": "MegaNicheFinder/1.0 (research; contact via zawar.me)"}

def _get(url, timeout=8):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")

def google_suggest(seed):
    """Return list of suggestions or None on failure."""
    try:
        q = urllib.parse.quote(seed)
        data = json.loads(_get(f"https://suggestqueries.google.com/complete/search?client=firefox&q={q}"))
        return data[1] if len(data) > 1 else []
    except Exception:
        return None

def youtube_suggest(seed):
    try:
        q = urllib.parse.quote(seed)
        data = json.loads(_get(f"https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q={q}"))
        return data[1] if len(data) > 1 else []
    except Exception:
        return None

def wikipedia_pageviews(title):
    """Monthly pageviews last ~3 months for exact title, or None."""
    try:
        t = urllib.parse.quote(title.replace(" ", "_"))
        url = (f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
               f"en.wikipedia/all-access/all-agents/{t}/monthly/2025100100/2026123100")
        data = json.loads(_get(url))
        items = data.get("items", [])
        return [i["views"] for i in items] if items else None
    except Exception:
        return None

def hackernews_buzz(seed):
    """Story count + total points for seed, or None."""
    try:
        q = urllib.parse.quote(seed)
        data = json.loads(_get(f"https://hn.algolia.com/api/v1/search?query={q}&tags=story&hitsPerPage=20"))
        hits = data.get("hits", [])
        return {"stories": data.get("nbHits", 0),
                "points": sum(h.get("points") or 0 for h in hits)}
    except Exception:
        return None

def reddit_community(subreddit):
    """Subscribers/active for a subreddit via public JSON, or None (often blocked)."""
    try:
        data = json.loads(_get(f"https://www.reddit.com/r/{subreddit}/about.json"))
        d = data.get("data", {})
        return {"subscribers": d.get("subscribers"), "active": d.get("accounts_active")}
    except Exception:
        return None

def collect_live(niche):
    """Collect all live signals for a niche dict. Each signal labelled live/missing."""
    seed = niche["seed"]
    out = {}
    gs = google_suggest(seed)
    out["google_suggest_count"] = {"value": len(gs) if gs is not None else None,
                                   "source": "live" if gs is not None else "missing",
                                   "samples": (gs or [])[:5]}
    ys = youtube_suggest(seed)
    out["youtube_suggest_count"] = {"value": len(ys) if ys is not None else None,
                                    "source": "live" if ys is not None else "missing",
                                    "samples": (ys or [])[:5]}
    if niche.get("wiki_title"):
        pv = wikipedia_pageviews(niche["wiki_title"])
        out["wiki_pageviews"] = {"value": pv, "source": "live" if pv else "missing"}
    hn = hackernews_buzz(seed)
    out["hn_buzz"] = {"value": hn, "source": "live" if hn else "missing"}
    if niche.get("subreddit"):
        rd = reddit_community(niche["subreddit"])
        out["reddit"] = {"value": rd, "source": "live" if rd else "missing"}
    gh = github_ecosystem(seed)
    out["github_ecosystem"] = {"value": gh, "source": "live" if gh else "missing"}
    qm = question_mining(seed)
    out["question_mining"] = {"value": qm, "source": "live" if qm else "missing"}
    ts = _ts()
    for v in out.values():
        v["timestamp"] = ts  # proof: freshness of this fetch
    return out

def github_ecosystem(seed):
    """Public GitHub repo search: total repos + top stars, or None.
    Unauthenticated rate limit is low; caller must accept missing."""
    try:
        q = urllib.parse.quote(seed)
        data = json.loads(_get(
            f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page=5"))
        items = data.get("items", [])
        return {"total_repos": data.get("total_count", 0),
                "top_stars": max([i.get("stargazers_count", 0) for i in items], default=0)}
    except Exception:
        return None

def question_mining(seed):
    """AnswerThePublic-style fan-out over public suggest endpoints.
    5 prefixes, Google only, to stay low-rate. Returns classified dict/None."""
    from questions import QUESTION_PREFIXES, classify_questions
    found, ok = [], False
    for p in QUESTION_PREFIXES:
        s = google_suggest(f"{p} {seed}")
        if s is not None:
            ok = True
            found.extend(s)
    if not ok:
        return None
    return classify_questions(found)

# ---- v3 real free sources ----
def pagespeed(url):
    """PageSpeed Insights API, no key (quota limited). Real lab+field data."""
    try:
        q=urllib.parse.quote(url,safe="")
        data=json.loads(_get(f"https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url={q}&strategy=mobile",timeout=30))
        lh=data.get("lighthouseResult",{}); audits=lh.get("audits",{})
        return {"performance_score":round((lh.get("categories",{}).get("performance",{}).get("score") or 0)*100),
                "lcp":audits.get("largest-contentful-paint",{}).get("displayValue"),
                "cls":audits.get("cumulative-layout-shift",{}).get("displayValue"),
                "source":"PageSpeed Insights API live"}
    except Exception:
        return None

def commoncrawl_count(domain):
    """Common Crawl index: captured URL count for domain. Real crawl data."""
    try:
        q=urllib.parse.quote(domain+"/*",safe="")
        txt=_get(f"https://index.commoncrawl.org/CC-MAIN-2025-30-index?url={q}&output=json",timeout=20)
        lines=[l for l in txt.splitlines() if l.strip()]
        return {"captured_urls_sample":len(lines),"source":"Common Crawl index live"}
    except Exception:
        return None

def site_signals(url):
    """Live fetch: title/meta/robots/sitemap presence. Real, own fetch."""
    import re
    base=url.rstrip("/")
    out={"source":"live fetch "+base}
    try:
        html=_get(base+"/",timeout=15)
        t=re.search(r"<title>(.*?)</title>",html,re.S|re.I)
        out["title"]=t.group(1).strip() if t else None
        out["has_meta_description"]=bool(re.search(r'name=["\']description',html,re.I))
        out["has_schema"]="application/ld+json" in html
    except Exception:
        return None
    for name,path in [("robots","/robots.txt"),("sitemap","/sitemap.xml")]:
        try:
            body=_get(base+path,timeout=10)
            out[name+"_ok"]=len(body)>0
            if name=="sitemap": out["sitemap_urls"]=body.count("<loc>")
        except Exception:
            out[name+"_ok"]=False
    return out

def gsc_csv_import(path):
    """Search Console own-site CSV export: real clicks/impressions/CTR/position.
    Ye ek hi jagah exact volume jaisa asal data milta hai: apni site ka."""
    import csv
    rows=[]
    with open(path,encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    def num(r,*keys):
        for k in keys:
            for kk in r:
                if kk.strip().lower()==k:
                    try: return float(str(r[kk]).replace(",","").replace("%",""))
                    except Exception: return None
        return None
    parsed=[{"query":r.get("Query") or r.get("query") or list(r.values())[0],
             "clicks":num(r,"clicks"),"impressions":num(r,"impressions"),
             "ctr_pct":num(r,"ctr"),"position":num(r,"position")} for r in rows]
    return {"badge":"LIVE REAL","source":"Search Console CSV import (own site)",
            "rows":parsed,"total_clicks":sum(p["clicks"] or 0 for p in parsed),
            "total_impressions":sum(p["impressions"] or 0 for p in parsed)}
