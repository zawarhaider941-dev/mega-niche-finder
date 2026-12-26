import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from scoring import score_niche, rank, live_growth, live_demand_boost

BASE = {"name": "Test", "seed": "test", "time_to_money": "1 week", "money_path": "x",
        "estimates": {"demand": 50, "growth": 50, "monetization": 50, "buyer_intent": 50,
                      "content_gap": 50, "fit": 50, "competition": 50, "difficulty": 50}}

def test_score_range():
    s = score_niche(BASE)
    assert 0 <= s["score"] <= 100 and 3 <= s["chance_percent_estimate"] <= 70

def test_live_boost_only_when_present():
    assert live_demand_boost({}) == 0
    assert live_demand_boost({"google_suggest_count": {"value": 10}}) == 10
    assert live_demand_boost({"google_suggest_count": {"value": None}}) == 0

def test_growth_missing_is_none():
    assert live_growth({}) is None
    assert live_growth({"wiki_pageviews": {"value": [100, 200]}}) == 100

def test_competition_penalises():
    a = score_niche(BASE)
    hard = json.loads(json.dumps(BASE)); hard["estimates"]["competition"] = 100
    assert score_niche(hard)["score"] < a["score"]

def test_rank_orders():
    weak = json.loads(json.dumps(BASE)); weak["name"] = "Weak"
    for k in weak["estimates"]: weak["estimates"][k] = 10
    ranked = rank([(weak, {}), (BASE, {})])
    assert ranked[0]["name"] == "Test"

def test_niches_file_valid():
    path = os.path.join(os.path.dirname(__file__), "..", "niches.json")
    niches = json.load(open(path))
    assert len(niches) >= 10
    for n in niches:
        assert score_niche(n)["score"] > 0


# ---- v2 module tests ----
from difficulty import estimate_difficulty
from trend import trend_velocity, pageview_velocity
from questions import classify_questions, content_gap
from authority import authority_proxy
from monetization import monetization, parse_price_anchors
from scoring import score_v2, data_quality

def test_difficulty_bands_and_label():
    d = estimate_difficulty(BASE, {})
    assert 0 <= d["score"] <= 100 and "estimate" in d["basis"]
    hard = json.loads(json.dumps(BASE)); hard["estimates"]["competition"] = 100
    hard["seed"] = "seo"
    assert estimate_difficulty(hard, {})["score"] > d["score"]

def test_trend_velocity_slope():
    assert pageview_velocity([100, 150, 200]) > 50
    assert pageview_velocity([200, 150, 100]) < 50
    assert pageview_velocity([100]) is None
    t = trend_velocity(BASE, {"wiki_pageviews": {"value": [100, 200, 400], "source": "live"}})
    assert t["label"] in ("exploding", "growing", "regular", "cooling/peaked")

def test_question_classify_buyer():
    c = classify_questions(["how much does seo cost", "what is seo", "best seo company near me"])
    assert c["total_unique"] == 3 and c["buyer_ratio"] > 0.5
    g = content_gap(BASE, {"question_mining": {"value": c, "source": "live"}})
    assert g["questions_found"] == 3

def test_authority_and_monetization():
    a = authority_proxy(BASE, {"github_ecosystem": {"value": {"total_repos": 5000, "top_stars": 2000}, "source": "live"}})
    assert a["github_repos"] == 5000 and 0 <= a["score"] <= 100
    assert parse_price_anchors("Rs25k website, $495 bundle") == [89.29, 495.0]
    m = monetization({**BASE, "money_path": "$495 + $249/mo"}, {})
    assert m["recurring_signal"] is True and m["score"] > 50

def test_score_v2_ci_and_grade():
    v2 = score_v2(BASE, {}, 50)
    lo, hi = v2["confidence_interval"]
    assert lo <= v2["score_v2"] <= hi and hi - lo > 20  # offline = wide CI
    assert v2["data_quality"]["grade"] == "D"
    live = {k: {"value": 1, "source": "live"} for k in
            ["google_suggest_count", "youtube_suggest_count", "hn_buzz",
             "github_ecosystem", "question_mining", "wiki_pageviews"]}
    assert data_quality(live)["grade"] == "A"
    v2b = score_v2(BASE, live, 50)
    assert (v2b["confidence_interval"][1] - v2b["confidence_interval"][0]) < (hi - lo)


from keyword_finder import analyze_keyword, classify_intent, cpc_proxy

def test_keyword_intent():
    assert classify_intent("buy shoes near me") == "transactional"
    assert classify_intent("best seo tools") == "commercial"
    assert classify_intent("how to rank a website") == "informational"

def test_keyword_analyze_all_in_one():
    r = analyze_keyword("bakery website design",
                        ["bakery website design cost", "bakery website templates"],
                        ["bakery website design tutorial"],
                        ["how much does bakery website design cost"])
    for key in ["intent", "difficulty_estimate", "monetization", "trend",
                "serp_title_ideas", "content_brief", "internal_link_plan",
                "schema_suggestion", "rank_checklist"]:
        assert key in r, key
    assert len(r["serp_title_ideas"]) == 5 and len(r["rank_checklist"]) >= 10
    assert "estimate" in r["monetization"]["basis"]

def test_cpc_proxy_labelled():
    c = cpc_proxy("best plumber near me cost", 60)
    assert c["cpc_proxy_usd_estimate"] > 0 and "not Google Ads" in c["basis"]

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("ALL PASS")

from expert_stack import (content_score, local_grid_score, rank_share_of_voice,
                          link_quality, geo_visibility, pr_opportunity, expert_registry)

def test_content_score_coverage():
    comp=["bakery website design cost menu online ordering gallery reviews"]*3
    good=content_score("# Bakery\nbakery website design cost menu online ordering gallery reviews "*5, comp, "bakery website")
    bad=content_score("hello world", comp, "bakery website")
    assert good["content_score"] > bad["content_score"] and good["grade"] in "ABC"

def test_local_grid_solv():
    r=local_grid_score([1,2,3,5,None,None,2,10,None])
    assert r["share_of_local_voice_pct"]==44.4 and r["atrp"]>r["arp"]

def test_rank_sov():
    r=rank_share_of_voice([("a",1000,1),("b",1000,None)])
    assert 40 < r["visibility_pct"] < 60 and r["top3"]==1

def test_link_quality_toxic():
    links=[{"domain":f"d{i}.com","anchor":"click here","trust":5,"topical_relevance":0.05} for i in range(5)]
    r=link_quality(links)
    assert r["toxic_links"]==5 and r["health_score"]<50

def test_geo_and_pr():
    runs=[{"prompt":"best bakery site","engine":"chatgpt","answer":"Zawar Haider builds","citations":["https://zawar.me/"]},
          {"prompt":"x","engine":"perplexity","answer":"others","citations":["https://example.com"]}]
    g=geo_visibility(runs,"Zawar Haider")
    assert g["mention_rate_pct"]==50.0
    p=pr_opportunity([{"title":"a","relevance":0.9,"outlet_authority":80,"days_left":1},
                      {"title":"b","relevance":0.1,"outlet_authority":20,"days_left":13}])
    assert p[0]["title"]=="a"
    assert expert_registry()["tools_documented"]==41

from honesty import live_real, range_estimate, no_data, volume_band, kd_band, cpc_band, audit_metric
def test_honesty_badges():
    assert live_real(10,"Google Suggest")["badge"]=="LIVE REAL"
    assert live_real(None,"x")["badge"]=="NO DATA"
    v=volume_band(60,10); assert v["badge"]=="RANGE ESTIMATE" and v["range"][0]<v["range"][1]
    assert kd_band(50)["range"]==[35,65]
    assert cpc_band(2)["range"][0]<2<cpc_band(2)["range"][1]
    assert audit_metric(v) and audit_metric(no_data())
    assert volume_band(None)["value"] is None
def test_gsc_csv_import(tmp_path=None):
    import tempfile, os
    from sources import gsc_csv_import
    fd,path=tempfile.mkstemp(suffix=".csv"); os.write(fd,b"Query,Clicks,Impressions,CTR,Position\nzawar haider,3,29,10.3%,10.4\n"); os.close(fd)
    r=gsc_csv_import(path)
    assert r["badge"]=="LIVE REAL" and r["total_clicks"]==3 and r["rows"][0]["position"]==10.4

from site_analyzer import analyze_site, detect_monetization, traffic_range, backlink_range, referral_traffic_range, anchor_analysis, gsc_links_import
def test_site_monetization_detect():
    m=detect_monetization('<script src="https://pagead2.googlesyndication.com/adsbygoogle.js?client=ca-pub-123"></script>')
    assert m["monetized"] and "AdSense" in m["signals"]
    assert detect_monetization("<p>hello</p>")["monetized"] is False
def test_site_traffic_honesty():
    t=traffic_range(sitemap_urls=30)
    assert t["badge"]=="RANGE ESTIMATE" and t["range"][0]<t["range"][1]
    g=traffic_range(gsc={"total_clicks":3,"total_impressions":29})
    assert g["badge"]=="LIVE REAL" and g["monthly_clicks"]==3
    assert traffic_range()["badge"]=="NO DATA"
def test_site_earning_range():
    r=analyze_site("https://x.example",html="adsbygoogle ca-pub-1",sitemap_urls=100)
    assert r["earning"]["badge"]=="RANGE ESTIMATE"
    r2=analyze_site("https://x.example",html="<p>hi</p>",sitemap_urls=100)
    assert r2["earning"]["badge"]=="NO DATA"
def test_backlink_honesty():
    b=backlink_range(commoncrawl_captures=50,github_mentions=5)
    assert b["badge"]=="RANGE ESTIMATE"
    assert backlink_range()["badge"]=="NO DATA"
    ref=referral_traffic_range(b); assert ref["badge"]=="RANGE ESTIMATE"
    a=anchor_analysis([{"anchor":"zawar","rel":""},{"anchor":"click","rel":"nofollow"}])
    assert a["dofollow_pct"]==50.0
def test_gsc_links_import():
    import tempfile,os
    fd,path=tempfile.mkstemp(suffix=".csv");os.write(fd,b"Site,Linking pages\nexample.com,5\ntest.com,2\n");os.close(fd)
    r=gsc_links_import(path)
    assert r["badge"]=="LIVE REAL" and r["referring_domains"]==2 and r["total_links"]==7

from innovation import (content_decay, keyword_cannibalization, topical_map,
                        broken_link_finder, unlinked_mentions, entity_eeat_audit,
                        schema_generator, hreflang_checker, migration_redirect_mapper)
def test_innovation_decay_cannibal():
    assert content_decay([("2026-10",100),("2026-11",80),("2026-12",40)])["status"]=="decaying"
    r=keyword_cannibalization([{"query":"seo multan","page":"/a","position":5},
                               {"query":"seo multan","page":"/b","position":9}])
    assert r["cannibalized_queries"]==1 and r["issues"][0]["winner"]=="/a"
def test_innovation_topical_links_mentions():
    m=topical_map("bakery website",["bakery website cost","how to build bakery site"])
    assert "money" in m["clusters"] and "guide" in m["clusters"]
    b=broken_link_finder({"index.html":'<a href="missing.html">x</a>'})
    assert b["count"]==1
    u=unlinked_mentions("Zawar Haider",[{"url":"x.com","text":"Zawar Haider made it","has_link":False}])
    assert u["unlinked_mention_urls"]==["x.com"]
def test_innovation_eeat_schema_migration():
    e=entity_eeat_audit('<a href="/about">About</a> Zawar Haider $495 "Person"',"Zawar Haider")
    assert e["checks"]["author_named"] and e["checks"]["real_price_shown"]
    s=schema_generator("Person",{"name":"Zawar Haider","url":"https://zawar.me"})
    assert "Zawar Haider" in s["json_ld"]
    assert hreflang_checker('<link hreflang="en" href="https://x.example/">')["issues"]
    mig=migration_redirect_mapper(["/old/about.html","/gone.html"],["/about.html"])
    assert len(mig["mapping"])==1 and mig["unmatched"]==["/gone.html"]

# ---- v3 competitor-first + proof rule tests ----
from scoring import score_v3, competitor_opportunity, V3_WEIGHTS, WEIGHTS
from proof import proof_bundle, proof_for_signal, proof_summary

def test_competitor_is_heaviest_weight():
    assert abs(WEIGHTS["competition"]) == max(abs(v) for v in WEIGHTS.values())
    assert V3_WEIGHTS["competitor_opportunity"] == max(V3_WEIGHTS.values())
    assert V3_WEIGHTS["competitor_opportunity"] > V3_WEIGHTS["demand"] + V3_WEIGHTS["growth"]

def test_competitor_gate_blocks_crowded():
    crowded = json.loads(json.dumps(BASE))
    crowded["seed"] = "seo"
    crowded["estimates"].update({"competition": 100, "demand": 100,
                                  "monetization": 100, "buyer_intent": 100,
                                  "content_gap": 0, "fit": 100})
    s = score_niche(crowded)
    assert s["v3"]["competitor"]["competitor_pressure"] >= 85
    assert s["v3"]["score_v3"] <= 45 and s["v3"]["verdict"] == "AVOID"

def test_fewer_competitors_rank_higher():
    easy = json.loads(json.dumps(BASE)); easy["name"] = "Easy"
    easy["estimates"]["competition"] = 15; easy["estimates"]["content_gap"] = 85
    hard = json.loads(json.dumps(BASE)); hard["name"] = "Hard"
    hard["estimates"]["competition"] = 90; hard["estimates"]["demand"] = 95
    ranked = rank([(hard, {}), (easy, {})])
    assert ranked[0]["name"] == "Easy"

def test_proof_no_proof_no_claim():
    missing = proof_for_signal("google_suggest_count", {"value": None, "source": "missing"}, "seo")
    assert missing["badge"] == "NO DATA" and missing["verified"] is False
    old = proof_for_signal("google_suggest_count", {"value": 5, "source": "live"}, "seo")
    assert old["badge"] == "UNVERIFIED" and old["verified"] is False  # no timestamp
    live = proof_for_signal("google_suggest_count",
                            {"value": 5, "source": "live", "timestamp": "2026-12-26T00:00:00+00:00"}, "seo")
    assert live["badge"] == "LIVE REAL" and live["sample_size"] == 5
    assert live["source_link"].startswith("https://suggestqueries.google.com/")
    b = proof_bundle(BASE, {})
    assert b["verified_count"] == 0 and b["confidence"] == "none"
    assert "NO DATA" in proof_summary(b)
    assert b["analyst_estimates"]["verified"] is False

# ---- hash-free / NO DATA audit fix (2026-12-26) ----
def test_keyword_spelling_no_hash_difference():
    # Mandatory audit pairs: sirf spelling badli, score farq zero.
    for a, b in [("plumber near me", "plumbers near me"), ("seo", "seoo")]:
        ra, rb = analyze_keyword(a), analyze_keyword(b)
        assert ra["difficulty_estimate"] == rb["difficulty_estimate"], (a, b)
        assert ra["monetization"] == rb["monetization"], (a, b)
        ra2 = analyze_keyword(a, [], [], [])
        rb2 = analyze_keyword(b, [], [], [])
        assert ra2["difficulty_estimate"] == rb2["difficulty_estimate"], (a, b)

def test_keyword_missing_live_no_fake_neutral():
    # Live suggestions missing: weight redistribute, fake 40/50 nahi.
    # Sirf generality bachta hai: 1 word = 100, 3 words = 56.
    assert analyze_keyword("seo")["difficulty_estimate"]["score"] == 100
    assert analyze_keyword("bakery website design")["difficulty_estimate"]["score"] == 56

def test_js_source_hash_free():
    path = os.path.join(os.path.dirname(__file__), "..", "docs", "assets", "app.js")
    src = open(path).read()
    assert "function hash(" not in src and "function rnd(" not in src
    assert "rnd(" not in src
    assert "NO DATA" in src and "NO_DATA_TERMS" in src

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("ALL PASS (full suite)")
