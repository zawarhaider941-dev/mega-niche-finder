#!/usr/bin/env python3
"""Mega Niche Finder CLI.
Usage: python3 src/cli.py [--offline] [--json out.json] [--html out.html] [niches.json]
Live signals from free public endpoints; --offline uses estimates only (labelled).
"""
import argparse, html, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from scoring import rank
from sources import collect_live

def load(path):
    with open(path) as f:
        return json.load(f)

def render_html(ranked):
    rows = ""
    for i, r in enumerate(ranked, 1):
        live = r["live_signals"]
        gs = live.get("google_suggest_count", {})
        live_txt = f"Google suggest: {gs.get('value')} ({gs.get('source')})" if live else "offline estimates"
        rows += (f"<tr><td>{i}</td><td><b>{html.escape(r['name'])}</b><br><small>{html.escape(r['money_path'])}</small></td>"
                 f"<td class='score'>{r['score']}</td><td>{r['chance_percent_estimate']}%</td>"
                 f"<td>{html.escape(r['time_to_money'])}</td><td><small>{html.escape(live_txt)}</small></td></tr>")
    return f"""<!doctype html><html><head><meta charset=utf-8><title>Mega Niche Finder</title>
<style>body{{font-family:system-ui;background:#302321;color:#F3EAE1;margin:2rem}}
table{{border-collapse:collapse;width:100%}}td,th{{padding:.6rem;border-bottom:1px solid #701F2C;text-align:left}}
.score{{font-size:1.4rem;color:#D45A48;font-weight:700}}small{{opacity:.75}}</style></head><body>
<h1>Mega Niche Finder</h1><p>Scores combine live signals (marked) with labelled analyst estimates. Chance is an estimate, never a promise.</p>
<table><tr><th>#</th><th>Niche</th><th>Score</th><th>Chance est.</th><th>Time to money</th><th>Live data</th></tr>{rows}</table>
</body></html>"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("niches", nargs="?", default=os.path.join(os.path.dirname(__file__), "..", "niches.json"))
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--html", dest="html_out")
    args = ap.parse_args()
    niches = load(args.niches)
    pairs = [(n, {} if args.offline else collect_live(n)) for n in niches]
    ranked = rank(pairs)
    for i, r in enumerate(ranked, 1):
        print(f"{i:2}. {r['name']:<42} score {r['score']:>5}  chance~{r['chance_percent_estimate']}%  {r['time_to_money']}")
    if args.json_out:
        with open(args.json_out, "w") as f:
            json.dump(ranked, f, indent=2)
    if args.html_out:
        with open(args.html_out, "w") as f:
            f.write(render_html(ranked))
    return ranked

if __name__ == "__main__":
    main()
