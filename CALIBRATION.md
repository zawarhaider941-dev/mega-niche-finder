# Trust Calibration — authentic, proof ke saath

Ground truth: `calibration/ground_truth.json` (GSC zawar.me real,
known keyword ordering, known ranked sites). Reproduce:
`python3 scripts/calibrate.py --write`

**Accuracy: 7/8 checks = 87.5% · Error rate: 12.5%**

| Check | Result | Proof / detail |
|---|---|---|
| GSC sitemap count matches tool | PASS | tool 30 vs GSC sitemap 30 |
| GSC impressions inside tool traffic band | FAIL | band 30-1800 vs real 29 impressions (28d) |
| Indexed ratio computed honestly | PASS | 9/30 = 30% indexed |
| Keyword demand ordering pairs correct | PASS | 15/15 pairs, order [85, 46, 40, 37, 28, 15] |
| Ranked sites DNS/fetch evidence present | PASS | 4 sites, sample sizes in ground_truth.json |
| Competitor gate blocks crowded niche | PASS | pressure 100, score 45 |
| Fewer competitors rank higher | PASS | easy-competition niche beats high-demand crowded niche |
| No proof = NO DATA | PASS | missing source labelled NO DATA/unverified |

Sach: sample chota hai (1 GSC site, 6 keywords, 4 sites).
Accuracy isi sample par hai, duniya bhar ka claim nahi.
GSC raw CSV export repo mein nahi, is liye woh proof incomplete hai;
owner CSV import se LIVE REAL upgrade hoga. Live SERP top-10 proof
abhi NO DATA hai, competitor strength proxy estimate/unverified hai.
No claim without proof: source + timestamp + sample size + confidence.
