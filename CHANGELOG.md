# Changelog

## v3.1 — 2026-12-26 hash hatao, NO DATA fix (audit)
- `hash()`/`rnd()` scoring se poori tarah hata diya. Spelling score nahi badlegi:
  `plumber near me` = `plumbers near me`, `seo` = `seoo` (JS + Python tests).
- 24 hash terms + geo split ab score ki jagah NO DATA. Demand live suggestions
  ke baghair NO DATA, trend missing par fake 50 nahi.
- Overall verdict sirf measurable signals se (live suggestions/trend, buyer
  words, ticket, skill, labelled difficulty band, competitor-first pressure).
  Missing source ka weight redistribute, fake neutral nahi.
- Demand/KD/CPC bands ke saath ek-line wajah. Labels: LIVE REAL /
  RANGE ESTIMATE / NO DATA.
- Python `keyword_finder`: missing suggestions par fake neutral 40 hata diya.

## v3.0 — 2026-12-26 competitor-first + proof + calibration
- Scoring: competitor opportunity 35% (heaviest), demand 10%, growth 5%.
  Hard gate pressure >=85 cap 45 AVOID, >=75 cap 58, >=65 cap 68.
- SERP weakness, authority gap, content gap explicit subscores.
- Proof bundle har niche: source link, timestamp, sample size, confidence.
  No proof = NO DATA/unverified. Proof column CLI/CSV/HTML/web competitor table.
- Live signals timestamped at fetch.
- Trust calibration: ground truth dataset (GSC zawar.me, keyword ordering,
  ranked sites), reproducible `scripts/calibrate.py`, published accuracy
  87.5% / error 12.5% on small sample, footer + CALIBRATION.md.
- AdSense 40 articles reordered easiest-competitor first (see seo-mastery plan).

## v2 — paid-tool methods combined, data honesty bands, site/backlink analyzer
## v1 — niche scoring, live suggest/Wikipedia/HN signals
