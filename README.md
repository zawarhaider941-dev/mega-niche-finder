# Mega Niche Finder v3 — competitor-first

Original niche scoring tool by Zawar Haider / bitu. Python stdlib only, no API key.

## What it does
Ranks niches by demand, growth, monetization, buyer intent, content gap, fit,
minus competition and difficulty. Live free signals adjust demand/growth;
analyst estimates are always labelled estimates. Chance is a heuristic
estimate, never a promise.

## Run
```bash
python3 src/cli.py --json reports/ranked.json --html reports/dashboard.html --csv reports/ranked.csv
python3 src/cli.py --offline          # estimates only, labelled
python3 tests/test_finder.py
```
Edit `niches.json` to add your own niches.

## Methods reverse-engineered (credited, clean-room, no code copied)
Research detail: `research-tools.md` — 10 tools studied: Exploding Topics,
Google Trends, Glimpse, AnswerThePublic, Ahrefs, SEMrush, Reddit/SubredditStats,
Product Hunt, Amazon/Etsy, YouTube/TikTok/Pinterest.
Combined here: autocomplete expansion (AnswerThePublic style), topic attention
trend (Wikipedia Pageviews, Exploding Topics style), community buzz
(Hacker News Algolia, Product Hunt style), transparent weighted score with
subscores. GitHub repos studied license-checked; MIT architecture lessons only,
GPL code not copied. Live sources are public endpoints, low rate, graceful
fallback; missing data is marked missing, never invented.

## Honesty rules
- Live vs estimated vs missing is printed in every report.
- Reddit public JSON is often blocked; shown as missing, not faked.
- Suggest count = demand breadth, not search volume. No fake volume numbers.

## v2 modules (paid-tool methods combined, clean-room)
Detail: `paid-tools-reverse.md` — Ahrefs, SEMrush, Moz, Exploding Topics,
Jungle Scout, Helium 10, Similarweb, SpyFu, AnswerThePublic, BuzzSumo,
Ubersuggest studied; methods approximated with free public data, labelled
estimates, paid data is not equal to ours.
- `src/difficulty.py` keyword difficulty estimator (competitor-strength idea)
- `src/trend.py` trend velocity (Wikipedia slope + HN buzz)
- `src/questions.py` content gap / question miner (autocomplete fan-out)
- `src/authority.py` competitor authority proxy (GitHub ecosystem)
- `src/monetization.py` ticket/recurring/buyer-word estimator
- score v2 with confidence interval + data quality grade A-D
- dashboard v2 niche comparison + CSV/JSON export

## Roadmap
- Daily snapshot DB for trend diffing
- Cross-source gate: cap score if fewer than 3 sources confirm
- Outlier ratio for YouTube niches, BSR tracking for Amazon niches
- Anchor calibration for Google Trends shape

## GitHub
Live: https://github.com/zawarhaider941-dev/mega-niche-finder

MIT License. See LICENSE.

## All-in-one Keyword Finder (anyone can use)
Web UI: `docs/index.html` (GitHub Pages). Python:
```bash
python3 src/keyword_cli.py "bakery website design" --html report.html --json report.json
```
Seed keyword gives: Google + YouTube suggestions, questions people ask,
search intent, difficulty estimate, CPC/monetization proxy (labelled
estimate, not real CPC), trend, SERP title ideas, content brief, internal
link plan, schema suggestion, rank checklist.

## Beginner guide: rank your site with this tool
1. Socho customer Google par kya likhega. Woh seed keyword dalo.
   Example: `bakery website design`, `plumber near me`, `seo services pakistan`.
2. Suggestions dekho. Jo keyword lamba aur specific ho (3+ words),
   difficulty kam hoti hai. `possible` ya `easy` band wala chuno.
3. Intent check karo. Buy/cost/near me = paisa wala page banao.
   How/what = guide wala page banao. Dono ek page par mat ghusao.
4. Ek page = ek keyword. Title ideas mein se ek chuno, apne words mein likho.
5. Content brief follow karo. Pehle 100 words mein seedha jawab.
   Questions wale hisse ko FAQ bana kar jawab do.
6. Asal proof dalo: apni photos, asal prices, apna naam. Fake review
   ya fake number dala to Google aur customer dono pakad lenge.
7. Internal links: apni site ke 3-5 relevant pages se is page ko link karo.
   Cluster pages banao jo tool ne suggest kiye, sab ko aapas mein link karo.
8. Schema suggestion add karo, Rich Results Test mein validate karo.
9. Page publish karke Google Search Console mein URL submit karo.
   1-2 haftay mein indexing check karo.
10. Backlinks: directories, profiles (GitHub, Behance, LinkedIn),
    guest posts. Link farm ya paid spam links kabhi nahi, site mar jayegi.
11. Har haftay Search Console mein position dekho. Page behtar karo,
    roz rewrite mat karo. Rank hafton se mahinon mein ata hai.
12. Sach: koi tool position 1 guarantee nahi kar sakta. Ye tool sahi
    keyword, sahi page aur sahi checklist deta hai. Kaam tumhara hai.

## Expert tools reverse engineering

41 expert tools, 11 categories: keyword, content, technical, links, local, rank, analytics, speed, schema, AI search, digital PR. Clean-room methods, implemented modules aur roadmap gaps: [expert-tools-reverse.md](expert-tools-reverse.md)

## Data honesty rule (v3)

Tool kabhi estimated ya galat data exact number bana kar nahi dega. Har metric teen halaton mein se ek hai:

- **LIVE REAL** — asal source + timestamp. Google/YouTube Suggest, Wikipedia pageviews, Hacker News, GitHub API, PageSpeed Insights, Common Crawl, live site fetch (meta/robots/sitemap), Search Console CSV import (apni site ka asal clicks/impressions/position).
- **RANGE ESTIMATE** — band + confidence. Volume, KD, CPC, score hamesha range mein, exact kabhi nahi.
- **NO DATA** — source missing hai to number banaya hi nahi jayega.

Sach: exact search volume, KD aur CPC paid tools ke clickstream panel aur Google Ads data se ate hain. Free mein exact mumkin nahi, jo tool exact free number de woh jhoot hai. Apni site ka asal data Search Console se ayega, CSV import module tayyar hai.

## Site Analyzer + Backlink Analyzer

Site link dalo: monetize hai ya nahi (AdSense/Ezoic/Mediavine/affiliate/Shopify/Woo/Stripe/PayPal/donation signals live fetch), monthly traffic, monthly earning, backlinks aur referral traffic.

Sach: Search Console sirf owner ki verified site ka data deta hai, dusri site ka GSC nahi mil sakta. Apni site GSC CSV + Links export import = LIVE REAL. Dusri site traffic/backlinks/earning = RANGE ESTIMATE, exact kabhi nahi. Exact backlink count Ahrefs index bhi estimate hai, asal referral traffic sirf owner GA4 mein hai.

## v3 competitor-first + proof + calibration (2026-12-26)
Zawar rule: **competitors jitne kam, site utni jaldi rank.** Competitor
opportunity (count/strength estimate + SERP weakness + authority gap +
content gap) sab se bara weight **35%** hai, demand+growth (15%) se zyada,
aur hard gate hai: pressure >=85 to score cap 45/AVOID, demand kitni bhi ho.
Proof rule: har claim source link + timestamp + sample size + confidence;
proof nahi to **NO DATA/unverified**. Live SERP top-10 proof abhi NO DATA hai.
Trust calibration: **7/8 = 87.5% accuracy, 12.5% error** (chota sample:
1 GSC site zawar.me, 6 keywords, 4 ranked sites). Detail `CALIBRATION.md`,
ground truth `calibration/ground_truth.json`, reproduce koi bhi:
`python3 scripts/calibrate.py --write`

## Related project

[PriceMyService](https://pricemyservice.app/) — free pricing calculators for local service businesses, built by Zawar Haider.
