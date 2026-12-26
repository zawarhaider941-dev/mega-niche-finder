# Mega Niche Finder v2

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
