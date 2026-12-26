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

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("ALL PASS")
