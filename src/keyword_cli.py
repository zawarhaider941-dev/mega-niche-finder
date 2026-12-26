#!/usr/bin/env python3
"""All-in-one keyword finder CLI. Anyone can use it, no API key.

Usage:
  python3 src/keyword_cli.py "bakery website design"
  python3 src/keyword_cli.py "seo services pakistan" --json out.json --html out.html
  python3 src/keyword_cli.py "plumber marketing" --offline
"""
import argparse, html, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from keyword_finder import analyze_keyword
from sources import google_suggest, youtube_suggest, question_mining, wikipedia_pageviews
from trend import pageview_velocity

def collect(seed, offline=False):
    if offline:
        return analyze_keyword(seed)
    gs = google_suggest(seed)
    ys = youtube_suggest(seed)
    qm = question_mining(seed)
    questions = []
    if qm:
        questions = qm.get("buyer_questions") or []
    trend = {"label": "unknown", "basis": "no Wikipedia title matched seed"}
    pv = wikipedia_pageviews(seed.title())
    vel = pageview_velocity(pv) if pv else None
    if vel is not None:
        trend = {"velocity_score": vel,
                 "label": "growing" if vel >= 56 else "regular" if vel >= 42 else "cooling",
                 "basis": "live Wikipedia pageviews slope (attention proxy)"}
    result = analyze_keyword(seed, gs, ys, questions, trend)
    result["live_status"] = {
        "google_suggest": "live" if gs is not None else "missing",
        "youtube_suggest": "live" if ys is not None else "missing",
        "question_mining": "live" if qm else "missing",
        "questions_found_total": (qm or {}).get("total_unique", 0),
    }
    return result

def render_html(r):
    def ul(items):
        return "<ul>" + "".join(f"<li>{html.escape(str(i))}</li>" for i in items) + "</ul>"
    b = r["content_brief"]
    return f"""<!doctype html><html><head><meta charset=utf-8>
<title>Keyword report: {html.escape(r['seed_keyword'])}</title>
<style>body{{font-family:system-ui;background:#302321;color:#F3EAE1;margin:2rem;max-width:900px}}
h1,h2{{color:#D45A48}}small{{opacity:.75}}</style></head><body>
<h1>{html.escape(r['seed_keyword'])}</h1>
<p>Intent: <b>{r['intent']}</b> · Difficulty est: <b>{r['difficulty_estimate']['score']}
({r['difficulty_estimate']['band']})</b> · CPC proxy est:
<b>${r['monetization']['cpc_proxy_usd_estimate']}</b> <small>(estimate, not real CPC)</small>
· Trend: <b>{html.escape(str(r['trend'].get('label')))}</b></p>
<h2>Google suggestions</h2>{ul(r['google_suggestions'])}
<h2>YouTube suggestions</h2>{ul(r['youtube_suggestions'])}
<h2>Buyer questions</h2>{ul(r['questions']['buyer_questions'])}
<h2>SERP title ideas</h2>{ul(r['serp_title_ideas'])}
<h2>Content brief</h2><p>H1: {html.escape(b['h1'])}<br>{html.escape(b['word_count_guide'])}</p>
{ul(b['sections'])}<p>{html.escape(b['eeat'])}</p>
<h2>Internal link plan</h2><p>{html.escape(r['internal_link_plan']['rule'])}</p>
{ul(r['internal_link_plan']['cluster_pages_to_create_or_link'])}
<h2>Schema suggestion</h2>{ul(r['schema_suggestion'])}
<h2>Rank checklist</h2>{ul(r['rank_checklist'])}
<p><small>{html.escape(r['honesty'])}</small></p>
</body></html>"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keyword")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--html", dest="html_out")
    args = ap.parse_args()
    r = collect(args.keyword, args.offline)
    print(f"Keyword: {r['seed_keyword']}")
    print(f"Intent: {r['intent']} | Difficulty est: {r['difficulty_estimate']['score']} "
          f"({r['difficulty_estimate']['band']}) | CPC proxy est: "
          f"${r['monetization']['cpc_proxy_usd_estimate']} | Trend: {r['trend'].get('label')}")
    print(f"Suggestions: Google {len(r['google_suggestions'])}, "
          f"YouTube {len(r['youtube_suggestions'])}, "
          f"buyer questions {len(r['questions']['buyer_questions'])}")
    print("Title ideas:")
    for t in r["serp_title_ideas"]:
        print(" -", t)
    print("Rank checklist: see --html report or README beginner guide.")
    if args.json_out:
        json.dump(r, open(args.json_out, "w"), indent=2)
    if args.html_out:
        open(args.html_out, "w").write(render_html(r))
    return r

if __name__ == "__main__":
    main()
