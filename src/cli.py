#!/usr/bin/env python3
"""Mega Niche Finder CLI v2.
Usage: python3 src/cli.py [--offline] [--json out.json] [--html out.html]
       [--csv out.csv] [niches.json]
Live signals from free public endpoints; --offline uses estimates only (labelled).
Ranking is by score_v2 (paid-tool methods combined, clean-room approximations).
"""
import argparse, csv, html, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from scoring import rank
from sources import collect_live

def load(path):
    with open(path) as f:
        return json.load(f)

def render_html(ranked):
    rows = ""
    for i, r in enumerate(ranked, 1):
        v2 = r["v2"]; m = v2["modules"]; ci = v2["confidence_interval"]
        dq = v2["data_quality"]
        def bar(v, color):
            return (f"<div style='background:#701F2C;height:8px;width:90px'>"
                    f"<div style='background:{color};height:8px;width:{max(0,min(100,v)):.0f}%'></div></div>"
                    f"<small>{v}</small>")
        rows += (
            f"<tr><td>{i}</td><td><b>{html.escape(r['name'])}</b><br>"
            f"<small>{html.escape(r['money_path'])}</small><br>"
            f"<small>trend: {m['trend_velocity']['label']} · KD est: "
            f"{m['keyword_difficulty']['band']} · data {dq['grade']} "
            f"({len(dq['live_sources'])} live)</small></td>"
            f"<td class='score'>{v2['score_v2']}<br><small>{ci[0]}–{ci[1]}</small></td>"
            f"<td>{r['score']}</td>"
            f"<td>{v2['chance_percent_estimate_v2']}%</td>"
            f"<td>{bar(m['monetization']['score'], '#D45A48')}</td>"
            f"<td>{bar(m['trend_velocity']['score'], '#C6A58D')}</td>"
            f"<td>{bar(m['content_gap']['score'], '#F3EAE1')}</td>"
            f"<td>{bar(m['keyword_difficulty']['score'], '#A52332')}</td>"
            f"<td>{bar(m['competitor_authority']['score'], '#701F2C')}</td>"
            f"<td>{html.escape(r['time_to_money'])}</td></tr>")
    return f"""<!doctype html><html><head><meta charset=utf-8>
<title>Mega Niche Finder v2</title>
<style>body{{font-family:system-ui;background:#302321;color:#F3EAE1;margin:2rem}}
table{{border-collapse:collapse;width:100%}}td,th{{padding:.6rem;border-bottom:1px solid #701F2C;text-align:left;vertical-align:top}}
.score{{font-size:1.4rem;color:#D45A48;font-weight:700}}small{{opacity:.75}}</style></head><body>
<h1>Mega Niche Finder v2</h1>
<p>Paid-tool methods combined clean-room (Ahrefs/SEMrush/Moz difficulty idea,
Exploding Topics velocity, AnswerThePublic questions, Similarweb/SpyFu authority
proxy, Jungle Scout monetization idea) approximated with free public data.
Estimates are labelled; this is not paid-tool data. Chance is an estimate,
never a promise. CI widens when live data is thin.</p>
<table><tr><th>#</th><th>Niche</th><th>Score v2 (CI)</th><th>v1</th><th>Chance est.</th>
<th>Money</th><th>Trend</th><th>Gap</th><th>KD est.</th><th>Authority</th>
<th>Time to money</th></tr>{rows}</table>
</body></html>"""

def write_csv(ranked, path):
    fields = ["rank", "name", "seed", "score_v2", "ci_low", "ci_high", "score_v1",
              "chance_percent_estimate_v2", "data_grade", "live_sources",
              "keyword_difficulty_est", "trend_velocity", "trend_label",
              "content_gap", "competitor_authority", "monetization",
              "questions_found", "buyer_ratio", "time_to_money", "money_path"]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for i, r in enumerate(ranked, 1):
            v2 = r["v2"]; m = v2["modules"]
            w.writerow({
                "rank": i, "name": r["name"], "seed": r["seed"],
                "score_v2": v2["score_v2"],
                "ci_low": v2["confidence_interval"][0],
                "ci_high": v2["confidence_interval"][1],
                "score_v1": r["score"],
                "chance_percent_estimate_v2": v2["chance_percent_estimate_v2"],
                "data_grade": v2["data_quality"]["grade"],
                "live_sources": ";".join(v2["data_quality"]["live_sources"]),
                "keyword_difficulty_est": m["keyword_difficulty"]["score"],
                "trend_velocity": m["trend_velocity"]["score"],
                "trend_label": m["trend_velocity"]["label"],
                "content_gap": m["content_gap"]["score"],
                "competitor_authority": m["competitor_authority"]["score"],
                "monetization": m["monetization"]["score"],
                "questions_found": m["content_gap"]["questions_found"],
                "buyer_ratio": m["content_gap"]["buyer_ratio"],
                "time_to_money": r["time_to_money"],
                "money_path": r["money_path"]})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("niches", nargs="?", default=os.path.join(os.path.dirname(__file__), "..", "niches.json"))
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--html", dest="html_out")
    ap.add_argument("--csv", dest="csv_out")
    args = ap.parse_args()
    niches = load(args.niches)
    pairs = [(n, {} if args.offline else collect_live(n)) for n in niches]
    ranked = rank(pairs)
    for i, r in enumerate(ranked, 1):
        v2 = r["v2"]; ci = v2["confidence_interval"]
        print(f"{i:2}. {r['name']:<42} v2 {v2['score_v2']:>5} ({ci[0]}-{ci[1]}) "
              f"v1 {r['score']:>5} chance~{v2['chance_percent_estimate_v2']}% "
              f"data {v2['data_quality']['grade']}  {r['time_to_money']}")
    if args.json_out:
        with open(args.json_out, "w") as f:
            json.dump(ranked, f, indent=2)
    if args.html_out:
        with open(args.html_out, "w") as f:
            f.write(render_html(ranked))
    if args.csv_out:
        write_csv(ranked, args.csv_out)
    return ranked

if __name__ == "__main__":
    main()
