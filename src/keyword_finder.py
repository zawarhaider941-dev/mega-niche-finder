"""All-in-one keyword finder (clean-room combination of paid-tool ideas).

Seed keyword -> suggestions, questions, intent, difficulty estimate,
CPC/monetization proxy (labelled estimate, NOT real CPC), trend, SERP title
ideas, content brief, internal link plan, schema suggestion, rank checklist.
Anyone can run it; no API key. Estimates are labelled, ranking never promised.
"""
import re
from questions import classify_questions, BUYER_WORDS

COMMERCIAL = ("best", "top", "review", "vs", "compare", "alternative", "cheap",
              "affordable", "price", "cost", "buy", "hire", "service", "near me")
TRANSACTIONAL = ("buy", "order", "book", "hire", "quote", "near me", "price",
                 "cost", "cheap", "discount", "deal")
INFORMATIONAL = ("how", "what", "why", "when", "guide", "tutorial", "tips",
                 "meaning", "example", "learn")

def classify_intent(keyword):
    k = keyword.lower()
    if any(w in k for w in TRANSACTIONAL):
        return "transactional"
    if any(w in k for w in COMMERCIAL):
        return "commercial"
    if any(k.startswith(w) or f" {w} " in f" {k} " for w in INFORMATIONAL):
        return "informational"
    return "navigational/general"

def cpc_proxy(keyword, difficulty_score):
    """Labelled proxy in USD. Real CPC needs Google Ads/paid data; this only
    ranks keywords by advertiser-value signals (buyer words + difficulty)."""
    k = keyword.lower()
    hits = sum(1 for w in COMMERCIAL + TRANSACTIONAL if w in k)
    base = 0.15 + hits * 0.55 + max(0, difficulty_score - 30) * 0.03
    return {"cpc_proxy_usd_estimate": round(min(base, 12.0), 2),
            "basis": "estimate only: buyer/commercial words + difficulty; not Google Ads CPC"}

def title_ideas(keyword):
    k = keyword.strip()
    cap = k[:1].upper() + k[1:]
    return [f"{cap}: Complete Guide (2026)",
            f"Best {cap} — Prices, Pros and How to Choose",
            f"How Much Does {cap} Cost? Honest Price Breakdown",
            f"{cap} Near You: What to Check Before You Buy",
            f"{cap} Mistakes That Waste Money (And How to Avoid Them)"]

def schema_suggestion(intent):
    if intent in ("transactional", "commercial"):
        return ["Service or Product", "FAQPage (visible FAQs only)",
                "BreadcrumbList", "LocalBusiness if real local business"]
    return ["Article", "FAQPage (visible FAQs only)", "BreadcrumbList",
            "HowTo only if real steps shown (no rich-result promise)"]

def content_brief(keyword, questions, intent):
    qs = questions[:8]
    return {
        "target_keyword": keyword,
        "intent": intent,
        "word_count_guide": "1200-2000 words if competitors are deep; match intent, not a magic number",
        "h1": title_ideas(keyword)[0],
        "sections": ["Direct answer in first 100 words",
                     "What it is / who it is for",
                     "Price or cost breakdown (real numbers only)",
                     "How to choose / step by step",
                     "Common mistakes",
                     "FAQs from real questions below",
                     "Clear call to action"],
        "faq_questions_to_answer": qs,
        "eeat": "Show real experience: own photos, real prices, named author, dates. No fake reviews/stats.",
    }

def internal_link_plan(keyword, suggestions):
    related = [s for s in suggestions if s.lower() != keyword.lower()][:6]
    return {"pillar_page": keyword,
            "cluster_pages_to_create_or_link": related,
            "rule": "Link pillar <-> each cluster page with descriptive anchor text; "
                    "link from homepage/services if relevant; no orphan pages."}

def rank_checklist():
    return [
        "1. Pick ONE keyword per page. Check intent matches your page type.",
        "2. Title tag: keyword early, under ~60 chars, click-worthy, honest.",
        "3. Meta description: benefit + keyword, ~150 chars, unique per page.",
        "4. One H1 with keyword. H2 sections answering real questions.",
        "5. Answer the main question in the first 100 words.",
        "6. Real proof: photos, prices, examples, named author. No fake claims.",
        "7. Internal links: 3-5 relevant pages link to this page.",
        "8. Images: descriptive filenames + alt text, compressed, WebP if possible.",
        "9. Schema: add suggested types, validate in Rich Results Test.",
        "10. Mobile + speed: test PageSpeed, fix LCP/CLS basics.",
        "11. Submit URL in Google Search Console, check indexing after 1-2 weeks.",
        "12. Get 2-3 real backlinks: directories, profiles, guest posts. No link farms.",
        "13. Track position weekly in Search Console. Improve page, do not rewrite daily.",
        "Honest: ranking takes weeks to months. Nobody can guarantee position 1.",
    ]

def analyze_keyword(seed, google_suggestions=None, youtube_suggestions=None,
                    questions=None, trend=None):
    """Pure combiner; caller supplies live lists (or None = missing)."""
    gs = google_suggestions or []
    ys = youtube_suggestions or []
    qs = questions or []
    all_sugg = sorted(set([s.lower() for s in gs + ys]))
    intent = classify_intent(seed)
    # Difficulty estimate: saturation + generality + commercial density.
    # Hash-free / NO DATA rule (2026-12-26 audit): missing live suggestions
    # ka weight redistribute hota hai, fake neutral 40/50 kabhi nahi.
    generality = max(0, 100 - (len(seed.split()) - 1) * 22)
    parts = [(generality, 0.35)]
    if google_suggestions is not None or youtube_suggestions is not None:
        saturation = min(100, len(all_sugg) * 4)
        parts.append((saturation, 0.4))
        if all_sugg:
            commercial_density = (sum(1 for s in all_sugg
                                      if any(w in s for w in COMMERCIAL)) /
                                  len(all_sugg) * 100)
            parts.append((commercial_density, 0.25))
    difficulty = round(sum(v * w for v, w in parts) /
                       sum(w for _, w in parts), 1)
    band = ("very easy" if difficulty < 20 else "easy" if difficulty < 35 else
            "possible" if difficulty < 55 else "difficult" if difficulty < 75 else "hard")
    qclass = classify_questions(qs)
    return {
        "seed_keyword": seed,
        "intent": intent,
        "google_suggestions": gs,
        "youtube_suggestions": ys,
        "all_suggestions_count": len(all_sugg),
        "questions": qclass,
        "difficulty_estimate": {"score": difficulty, "band": band,
                                "basis": "estimate: suggestion saturation + generality + commercial density"},
        "monetization": cpc_proxy(seed, difficulty),
        "trend": trend or {"label": "unknown", "basis": "no trend data supplied"},
        "serp_title_ideas": title_ideas(seed),
        "content_brief": content_brief(seed, qclass["buyer_questions"] or qs, intent),
        "internal_link_plan": internal_link_plan(seed, all_sugg),
        "schema_suggestion": schema_suggestion(intent),
        "rank_checklist": rank_checklist(),
        "honesty": "Suggestions/questions live if fetched; difficulty/CPC are labelled estimates; ranking never guaranteed.",
    }
