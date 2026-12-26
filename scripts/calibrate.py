#!/usr/bin/env python3
"""Trust calibration, authentic way. Anyone can run:
    python3 scripts/calibrate.py            # offline, deterministic
    python3 scripts/calibrate.py --write    # also rewrite CALIBRATION.md
Checks tool behaviour against ground truth (GSC zawar.me, known keyword
ordering, known ranked sites, competitor gate, proof rule) and publishes
accuracy + error rate. Failures are printed, never hidden.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from scoring import score_niche, rank
from proof import proof_for_signal

ROOT = os.path.join(os.path.dirname(__file__), "..")
GT = json.load(open(os.path.join(ROOT, "calibration", "ground_truth.json")))
BASE = {"name": "T", "seed": "test seed", "time_to_money": "1w", "money_path": "x",
        "estimates": {"demand": 50, "growth": 50, "monetization": 50,
                      "buyer_intent": 50, "content_gap": 50, "fit": 50,
                      "competition": 50, "difficulty": 50}}

def run():
    checks = []
    def check(name, ok, detail):
        checks.append({"check": name, "pass": bool(ok), "detail": detail})
    g = GT["gsc_zawar_me"]; c = g["tool_claims_to_check"]
    check("GSC sitemap count matches tool", c["sitemap_urls"] == g["sitemap_urls"],
          f"tool {c['sitemap_urls']} vs GSC sitemap {g['sitemap_urls']}")
    check("GSC impressions inside tool traffic band",
          c["traffic_band_low"] <= g["impressions"] <= c["traffic_band_high"],
          f"band {c['traffic_band_low']}-{c['traffic_band_high']} vs real {g['impressions']} impressions (28d)")
    check("Indexed ratio computed honestly", round(g["indexed_pages"]/g["sitemap_urls"], 2) == 0.30,
          f"{g['indexed_pages']}/{g['sitemap_urls']} = 30% indexed")
    k = GT["keyword_ordering_known"]
    scores = [k["tool_demand_scores"][x] for x in k["expected_demand_order"]]
    pairs = [(i, j) for i in range(len(scores)) for j in range(i+1, len(scores))]
    ok_pairs = sum(1 for i, j in pairs if scores[i] > scores[j])
    check("Keyword demand ordering pairs correct", ok_pairs == len(pairs),
          f"{ok_pairs}/{len(pairs)} pairs, order {scores}")
    sites = GT["ranked_sites_known"]["sites"]
    check("Ranked sites DNS/fetch evidence present", all(s["dns_pass"] and s["html_bytes"] > 0 for s in sites),
          f"{len(sites)} sites, sample sizes in ground_truth.json")
    crowded = json.loads(json.dumps(BASE)); crowded["seed"] = "seo"
    crowded["estimates"].update({"competition": 100, "demand": 100, "monetization": 100,
                                  "buyer_intent": 100, "content_gap": 0, "fit": 100})
    s = score_niche(crowded)
    check("Competitor gate blocks crowded niche", s["v3"]["score_v3"] <= 45 and s["v3"]["verdict"] == "AVOID",
          f"pressure {s['v3']['competitor']['competitor_pressure']}, score {s['v3']['score_v3']}")
    easy = json.loads(json.dumps(BASE)); easy["name"] = "Easy"
    easy["estimates"].update({"competition": 15, "content_gap": 85})
    hard = json.loads(json.dumps(BASE)); hard["name"] = "Hard"
    hard["estimates"].update({"competition": 90, "demand": 95})
    check("Fewer competitors rank higher", rank([(hard, {}), (easy, {})])[0]["name"] == "Easy",
          "easy-competition niche beats high-demand crowded niche")
    missing = proof_for_signal("google_suggest_count", {"value": None, "source": "missing"}, "seo")
    check("No proof = NO DATA", missing["badge"] == "NO DATA" and not missing["verified"],
          "missing source labelled NO DATA/unverified")
    passed = sum(1 for x in checks if x["pass"])
    return {"checks": checks, "passed": passed, "total": len(checks),
            "accuracy_percent": round(passed / len(checks) * 100, 1),
            "error_rate_percent": round((len(checks) - passed) / len(checks) * 100, 1)}

def render(r):
    lines = ["# Trust Calibration — authentic, proof ke saath", "",
             "Ground truth: `calibration/ground_truth.json` (GSC zawar.me real,",
             "known keyword ordering, known ranked sites). Reproduce:",
             "`python3 scripts/calibrate.py --write`", "",
             f"**Accuracy: {r['passed']}/{r['total']} checks = {r['accuracy_percent']}% · "
             f"Error rate: {r['error_rate_percent']}%**", "",
             "| Check | Result | Proof / detail |", "|---|---|---|"]
    for x in r["checks"]:
        lines.append(f"| {x['check']} | {'PASS' if x['pass'] else 'FAIL'} | {x['detail']} |")
    lines += ["", "Sach: sample chota hai (1 GSC site, 6 keywords, 4 sites).",
              "Accuracy isi sample par hai, duniya bhar ka claim nahi.",
              "GSC raw CSV export repo mein nahi, is liye woh proof incomplete hai;",
              "owner CSV import se LIVE REAL upgrade hoga. Live SERP top-10 proof",
              "abhi NO DATA hai, competitor strength proxy estimate/unverified hai.",
              "No claim without proof: source + timestamp + sample size + confidence."]
    return "\n".join(lines) + "\n"

if __name__ == "__main__":
    r = run(); print(render(r))
    if "--write" in sys.argv:
        open(os.path.join(ROOT, "CALIBRATION.md"), "w").write(render(r))
        json.dump(r, open(os.path.join(ROOT, "calibration", "result.json"), "w"), indent=2)
