# Paid tools reverse-engineered (methods only, clean-room)

No code, UI, branding or data copied. No paywall bypass, no login scraping.
Each method below is the public idea; our module approximates it with free
public data and labels every estimate. Paid data is NOT equal to ours.

| Tool | Core signal / algorithm idea | Free approximation here | Cannot replicate |
|---|---|---|---|
| Ahrefs | Keyword Difficulty from referring domains of top-10 ranking pages, log scale, no on-page factors | `difficulty.py`: competition estimate + suggest saturation + authority proxy + seed generality | Backlink index, real referring domains, search volume |
| SEMrush | KD% from median referring domains, authority score, dofollow ratio, SERP features; Personal KD vs your domain | Same estimator + band labels; fit score acts as personalisation | Authority Score, SERP feature data, volume/CPC database |
| Moz | Difficulty from Page/Domain Authority of page one, CTR-weighted | Authority proxy feeds difficulty | DA/PA link graph |
| Exploding Topics | Scan web/social/search, detect early growth, exploding/regular/peaked, long history + projection | `trend.py`: Wikipedia pageview slope + HN buzz + analyst growth, same labels | Cross-web scanning, 15y search history, projection model, human vetting |
| Jungle Scout | Amazon product database, sales/revenue estimates from rank+price, opportunity finder (volume, trend, competition, seasonality) | `monetization.py`: ticket anchors + recurring + buyer words | Amazon sales/BSR/revenue data |
| Helium 10 | Black Box product filters, demand analyzer, keyword volume/competition | Monetization + difficulty + gap combined score | Amazon/Walmart marketplace data |
| Similarweb | Traffic/market-share estimates from panels + ISP/clickstream | `authority.py`: GitHub ecosystem size proxy | Traffic estimates, audience data |
| SpyFu | Competitor keywords, ad spend estimate = CPC x clicks, keyword overlap | Authority + buyer-word intent proxy | CPC, ad history, competitor keyword lists |
| AnswerThePublic | Autocomplete fan-out: questions, prepositions, comparisons grouped by intent | `questions.py` + suggest fan-out (how/what/why/best/cost of) | Volume/CPC per question, multi-source (TikTok/Amazon/AI) |
| BuzzSumo | Content performance: shares, engagement, top content by topic/domain | HN buzz + question breadth as content-demand proxy | Social share database, journalist/influencer data |
| Ubersuggest | Keyword volume, difficulty, CPC, intent from large keyword DB + autocomplete ideas | Suggest breadth + difficulty estimate + buyer intent | Volume/CPC database, rank tracking |

## Combined v2 score
Money 22 + buyer intent 16 + trend velocity 14 + content gap 12 + fit 12 +
v1 score 10, minus difficulty 8 and authority 6, normalised 0-100.
Confidence interval widens as live sources drop; data grade A-D counts live
sources only. Chance is a capped heuristic estimate, never a promise.

## Honest limits
- Suggest count is demand breadth, not search volume. No volume is invented.
- Difficulty/authority are relative ranking proxies, not Ahrefs/SEMrush/Moz numbers.
- GitHub ecosystem only proxies tech-adjacent competition; irrelevant niches
  get noisy authority. Reddit often blocked -> marked missing.
- PKR anchors converted at rough 280/USD for comparison only.
