# Mega Niche Finder — Research: 10 Tools + GitHub Repos
Date: 2026-12-26. Clean-room: methods/signals only, no code copied. Prices/limits as reported Dec 2026 in sources; verify before relying.

## Summary table
| # | Tool | Best signal | Free limit | Core weakness |
|---|---|---|---|---|
|1|Exploding Topics|Early multi-source growth + human curation|Public list, no tracking; Pro $39/mo annual|Global volume, long window flatters flat terms, API $1k/mo|
|2|Google Trends|Relative demand shape, seasonality, rising/breakout|Free, no published cap (rate limits in practice)|0-100 relative, sampled, low-volume = 0|
|3|Glimpse|Absolute volume overlay on Trends|10 lookups/mo; API 5 interest/day free|Estimate, opaque calibration, $99/mo paid|
|4|AnswerThePublic|Autocomplete question breadth|3 searches/day, export 30, volume 2 branches|Phrasing not demand size; volume Google-only prev month|
|5|Ahrefs free|KD (referring domains top10) + ideas|100-150 ideas/search, no account|No SERP/TP/filters free; KD ignores on-page/intent|
|6|SEMrush|Volume+KD%+intent+CPC+clusters|10 reports/day, 10 rows, no export|Teaser free; estimates differ 3-7x across tools|
|7|Reddit/SubredditStats|Pain language, community growth/overlap|Free no login|Collector not robust, subs != active, no API/export|
|8|Product Hunt|Early-adopter validation, featured curation|Free browse/launch|~3.6% featured, points != upvotes, tech/AI skew, 24h spike|
|9|Amazon/Etsy search|Buyer intent: autocomplete, BSR, sales/reviews|Free manual unlimited|No volume, BSR category-relative, scraping ToS risk|
|10|YouTube/TikTok/Pinterest|Platform-native rising + content gap|Free (business acct Pinterest, login TikTok)|Walled garden, region/audience skew, viral != buying|

---

## 1. Exploding Topics
- **Signals:** search growth %, volume, channel breakdown (social/search/forums/ecommerce/GitHub/Kickstarter/podcasts), trending products/startups, meta-trends (clusters).
- **Scoring inferred:** ML pattern detection on historical trajectories / velocity spikes across unstructured signals, then human analysts filter fads; rank by growth over selectable windows (default long, e.g. 2y public). Not a single published score.
- **Data source:** proprietary aggregation; Semrush-owned (acquired 2024), 1.1M+ trends, daily refresh reported.
- **Free limits:** public trend list/newsletter, basic graphs; no tracking/forecast/export. Pro $39/$99/$249 mo billed annually, 7-day trial; API separate ~$1,000/mo/1k req.
- **Weakness:** discovery not measurement; global not country volume, products not country-filterable; long window can make flat look rising; paywall for depth.
- Sources: https://www.therundown.ai/tools/exploding-topics ; https://www.risingtrends.co/blog/exploding-topics-review ; https://toolsrankai.com/tools/exploding-topics

## 2. Google Trends
- **Signals:** interest over time/region/category, related topics/queries Top vs Rising, Breakout (>5,000% vs prior period), seasonality, comparison of phrasings (up to 5).
- **Scoring:** sampled anonymized searches, each point divided by total searches geo/time (share), scaled 0-100 to peak in window. Rising = % growth vs preceding equal period.
- **Data source:** Google (+YouTube) search sample; realtime 7d hourly, non-realtime from 2004 lag ~36h; repeats/low volume thresholded out.
- **Free limits:** fully free; unofficial programmatic access rate-limited (429) and ToS-risk; official Trends API alpha invite-only since Jul 2025.
- **Weakness:** no absolute volume; resampling variance; changing window rescales all; niche long-tail reads 0; share growth != count growth.
- Sources: https://dataswans.com/en/google-trends-how-to-find-out-what-people-are-really-searching-for-guide/ ; https://newsinitiative.withgoogle.com/resources/trainings/basics-of-google-trends/ ; https://marketeer.pro/blog/read-google-trends-content-planning

## 3. Glimpse
- **Signals:** estimated absolute monthly volume, growth rate, seasonality, 12-mo forecast, alerts/tracked keywords, channel breakdown overlay on Trends.
- **Scoring inferred:** calibration model mapping Trends 0-100 to volume using undisclosed anchors/keyword database; forecast = time-series extrapolation. Treat as estimate band, not count.
- **Data source:** calibrated to Google Trends; broader source described vaguely, not fully disclosed.
- **Free limits:** Hobbyist 10 lookups/mo full data; Pro $99/mo 100 lookups/25 tracked, Expert $299/mo (reported, no public pricing page). API: 5 search-interest req/day free, volume first 3 free then $2/mo-granularity each.
- **Weakness:** opaque calibration error unknown per niche; tiny free quota; price; still inherits Trends sampling.
- Sources: https://www.aeolists.com/blog/google-trends-alternatives/ ; https://invisible.is/blog/tools/glimpse-vs-google-trends ; https://beta.meetglimpse.com/google-trends-api/

## 4. AnswerThePublic
- **Signals:** autocomplete expansions grouped questions/prepositions/comparisons/alphabeticals/numbers/related; People Also Ask; volume+CPC (Google, prev month) on branches.
- **Scoring inferred:** no demand score; breadth/count of distinct modifiers + optional volume sorting. Alphabet-soup probing (seed + a-z, who/what/how, for/with, vs/like).
- **Data source:** autocomplete Google, Bing, YouTube, TikTok, Instagram, Amazon; Google Shopping; AI prompt suggestions are keyword-derived, not real ChatGPT logs.
- **Free limits:** 3 searches/day account (1 no account reported), volume/CPC 2 branches, XLSX export 30 keywords, 30 AI responses/mo.
- **Weakness:** phrasing breadth != volume/profit; autocomplete biased by location/language/trending; no difficulty/competition.
- Sources: https://coolkeypoint.com/blog/answerthepublic-guide ; https://digitaltreed.com/guides/answerthepublic ; https://blog.rocksalt.ai/answerthepublic-vs-alsoasked-vs-reddit-mining-tools?hs_amp=true

## 5. Ahrefs free
- **Signals:** keyword ideas (phrase + questions), volume, KD 0-100, CPC/intent; paid: Traffic Potential, Parent Topic, clicks/CPS, SERP.
- **Scoring:** KD = logarithmic function of avg referring domains to top-10 pages (KD40 ≈ 56 RD reported). TP = organic traffic of #1 page across all its keywords. Volume = clickstream + search data model estimates.
- **Data source:** Ahrefs crawl/link index + clickstream; tabs Google/Bing/YouTube/Amazon in free generator.
- **Free limits:** Keyword Generator no account, 100-150 ideas/search (100 keywords+50 questions), KD only first ~10 reported; no filters/SERP/TP/export. Ahrefs Free account = own verified site only, no keyword research.
- **Weakness:** KD ignores on-page, brand, intent, SERP features/AI overviews; volume undercounts long-tail; free is sampler.
- Sources: https://professionalstoolkit.com/articles/ahrefs-keyword-research ; https://www.comparebiztech.com/ahrefs-free-keyword-generator-vs-semrush/ ; https://misarseo.com/blogs/ahrefs-keyword-tool-free-generator-vs-keywords-explorer

## 6. SEMrush
- **Signals:** volume (country+global), KD%, intent, CPC, competitive density, 12-mo trend, SERP features, topical clusters/subgroups in Keyword Magic.
- **Scoring inferred:** KD% multi-factor model of top-10 authority/backlinks/content (bands 0-14 very easy, 15-29 easy, 30-49 possible, 50+ difficult); PKD personalizes to your domain (paid). Volume = 12-mo average, third-party + clickstream, monthly update.
- **Data source:** 27B+ keyword DB, 142 regional DBs reported.
- **Free limits:** account 10 reports/day shared, 10 rows/report, no export/PKD; signed-out keyword tool ~3 searches.
- **Weakness:** free rows too few to cluster; cross-tool volume variance huge (same kw 3.6k-9.9k reported); compare only within tool.
- Sources: https://www.blogginghouse.com/semrush-keyword-research/ ; https://triedthestack.com/seo/semrush-keyword-research-free-limits/ ; https://www.sayseo.co.uk/semrush-keyword-research

## 7. Reddit / SubredditStats
- **Signals:** subscribers, growth/day-week-month, posts/day, comments/day, engagement ratio, active ratio, keyword frequency in comments over time, user-overlap adjacent communities; qualitative pain/complaint language in posts.
- **Scoring inferred:** raw rankings per dimension, no composite; our inferred score: growth% × posts/day × comments/post, penalize subs with low active ratio (<0.3% warning, >1% strong reported).
- **Data source:** Reddit public data collector (SubredditStats hobby project).
- **Free limits:** free, no login, no paid tier; no API/export/alerts.
- **Weakness:** maintainer warns collector not robust, directional only; subscriber inflation (auto-subscribe era); Reddit API now approval/terms gated for commercial use; vocal minority bias.
- Sources: https://www.marketraa.com/tools/subredditstats/ ; https://harkn.dev/blog/subreddit-stats-find-right-communities ; https://www.marketraa.com/comparisons/socialgrep-vs-subredditstats-2026/

## 8. Product Hunt
- **Signals:** featured status, points, comments depth, maker replies, vote velocity first 2-4h, voter account age/activity, category leaderboard day/week/month, follows.
- **Scoring:** two-stage: human curation featured (~8,127/223,101 = 3.6% in 2026 reported; criteria useful/novel/high-craft/creative) then private points formula (upvote != point; authenticity, engagement, featured status, time). Median #1 ~377 points, #5 ~160 (4 weeks to 20 Dec 2026 reported).
- **Data source:** PH community launches/votes/comments; API available with limits.
- **Free limits:** browse/launch free; distribution concentrated 24h from 12:01 PT.
- **Weakness:** tech/AI early-adopter skew, not mass market; pre-built audience dominates; gaming/fake votes discounted; spike != retention/revenue.
- Sources: https://swapfire.co/guides/how-to-rank-on-product-hunt ; https://clickstrike.com/blog/product-hunt-launch-guide/ ; https://makers.page/blog/how-to-launch-on-product-hunt

## 9. Amazon / Etsy search
- **Signals:** autocomplete (buyer phrasing), result count, BSR (hourly, category rank, lower=more recent sales), Movers & Shakers 24h gainers, New Releases/Most Wished, review count+velocity (30-90d), price, Etsy sales count/bestseller badge/shop age, frequently-bought adjacency.
- **Scoring inferred:** demand-supply gap: autocomplete presence + multiple top listings with sales/reviews (proven) but top-10 weak (low reviews, generic) = opening. Rules reported: KDP BSR <50k strong, 100-500k sweet spot general, >1M weak — category-dependent, never universal.
- **Data source:** marketplace own search/sales systems; no official volume API for sellers (Brand Analytics gated).
- **Free limits:** manual unlimited; bulk/automated scraping violates ToS, use official APIs/manual sampling.
- **Weakness:** no search volume; BSR not comparable across categories; sponsored placement pollutes rank; seasonality/trademark traps.
- Sources: https://justcolorkids.com/blog/coloring-book-niche-research-before-you-generate ; https://promptlounge.tech/prompts/best-selling-niche-finder-framework-prompt ; https://www.trendlytic.io/blog/how-to-find-low-competition-keywords

## 10. YouTube / TikTok / Pinterest trends
- **Signals:** YT Studio Trends: audience+similar searches 28d, content gaps, breakout videos, outlier views/subscribers & views/channel-median. TikTok Creative Center: trending hashtags/songs/creators/videos by country/industry/window + trendlines; Creator Search Insights: popular searches + content-gap filter. Pinterest Trends: top searches/saves/shopping by region up to 2y, Predicts yearly forecast.
- **Scoring inferred:** platform-internal velocity vs baseline (hashtag views growth, search growth), gap = high search / low supply; outlier ratio is strongest niche signal (small channel, big views = topic demand > creator demand).
- **Data source:** each platform own search/watch/save data — most direct for that platform.
- **Free limits:** all free; Pinterest business account for audience view, some regions only; TikTok login/business, audience topics 1,000+ followers; YT Studio needs own channel.
- **Weakness:** walled garden (rising on one != rising elsewhere), viral entertainment != purchase intent, hashtag data weakening, region availability.
- Sources: https://postease.co/blog/trend-research-tools-by-platform ; https://worthwatchingbook.com/references/trends/ ; https://brandmentions.com/blog/how-to-find-trending-hashtags/

---

## GitHub repos — license verified from search/GitHub metadata, clean-room lessons only
Rule applied: MIT/Apache/BSD = learn architecture (still write own code); GPL/NOASSERTION/custom = do not copy, idea-level only. Re-verify LICENSE file at build time — licenses change, some repos below are new/small.

| Repo | License (verified in source) | Architecture lesson |
|---|---|---|
| stufently/google-keyword-ai-mcp — https://stufently.github.io/google-keyword-ai-mcp/ | MIT | Layered: providers (Autocomplete/Trends/Keyword Planner/Search Console) -> domain models -> transparent weighted 0-100 score + deterministic lexical clusters -> CLI/MCP same versioned envelope; completeness/warnings fields when provider partial; dry-run before expensive research. Best blueprint. |
| quantumproxies/keyword-research-tool | MIT (GitHub metadata) | Seed expansion probes: questions/alphabet/prepositions/comparisons, keep probe provenance + relevance score per keyword, JSON/CSV out; monitor diff (new/dropped suggestions). Note: runs on paid API, code free. |
| TreasureLanders/signalfold — https://github.com/TreasureLanders/signalfold | MIT | Modular single-file tools (outliers/keywords/trending/competitors), public YT Data API only; keyword score approx from autocomplete rank + views/day + channel size of top results — label approximation. |
| WealthRxAi/tubedesk — https://github.com/WealthRxAi/tubedesk | MIT | Quota budgeting (reserve units, spend spare on daily outlier index), local DB grows own searchable history, views÷median & views÷subs outliers, niche finder = small/young channels outsized views, score history rising/dropped. |
| ScrapeCreators/social-media-research-skills — https://github.com/ScrapeCreators/social-media-research-skills | MIT | Workflow skills separation: trend-discovery / comment-mining / product-demand / social-listening each with evidence table output; public-data only boundary. Depends on paid scraping API. |
| brightdata/trendscan | MIT (README) | Multi-source collect -> agent analysis -> report; lesson is pipeline shape, but depends on paid Bright Data/Gemini — avoid dependency. |
| halstonblim/reddit_sentiment_pipeline — https://github.com/halstonblim/reddit_sentiment_pipeline | MIT | Scheduled scrape -> parquet dataset -> scoring -> dashboard, config-driven subreddit list; raw/processed separation. |
| RS-labhub/secret-scraper | MIT (GitHub metadata) | Single-stack, local-only storage, aggregate GitHub Trending + PH leaderboard daily/weekly/monthly; privacy/no-backend pattern. |
| GeneralMills/pytrends — https://github.com/GeneralMills/pytrends | CONFLICT: Apache-2.0 reported, GitHub NOASSERTION, one source Apache+Commons Clause; archived Apr 2025 | DO NOT COPY until LICENSE read directly. Lesson: unofficial endpoint wrapper breaks on frontend change + 429s; need cache/backoff/fallback provider abstraction. |
| rmak78/keyword-suggest-tool | GPL-2.0 | DO NOT COPY. Idea only: multi-engine autocomplete (Google/Bing/Amazon/eBay) via server proxy to avoid CORS, merge/dedupe, CSV export. Reimplement clean-room. |
| affectionatec/niche-radar-alpha spec — https://github.com/affectionatec/niche-radar-alpha/blob/HEAD/docs/spec.md | Spec only, license unverified | Spec pattern: 5 sources (Trends/Reddit/HN/GitHub/YouTube), cross-validate social pain vs search trend, daily scored report, rate-limit table per source, retry exponential backoff. |
| meka-im/google-trends-for-agent — https://github.com/meka-im/google-trends-for-agent | MIT claimed in README | Calibration anchors idea (Glimpse-like): anchor keywords with known Ads volume to convert relative->absolute; CLI+MCP surfaces; unofficial endpoint warning. Verify anchors method before trusting numbers. |

Other license notes: PRAW BSD-2 (Reddit wrapper, per niche-radar spec), trendspyg/trendspy MIT reported but unofficial Trends access = ToS risk regardless of code license. Code license != data rights.

## Top methods to combine (recommended scoring design)
1. **Autocomplete alphabet-soup expansion** (AnswerThePublic + Amazon/Etsy/YT/TikTok suggest): cheapest seed->long-tail breadth, keep provenance probe. Demand existence, not size.
2. **Trends shape + anchor calibration** (Google Trends + Glimpse method): slope 90d/12mo/5y, seasonality index, breakout flag; calibrate absolute band with 2-3 anchor keywords of known volume (Ads/Ahrefs free), report range not point.
3. **Competition gap score** (Ahrefs KD logic + marketplace): top-10 referring domains / review counts / shop strength vs demand; opportunity = demand percentile − competition percentile.
4. **Outlier ratio** (YouTube/TikTok/PH): views÷subs, views÷channel median, points velocity, small creator breakout = topic pull. Strongest early signal.
5. **Pain mining** (Reddit comments + reviews): frequency of complaint/question phrases, keyword frequency trend, overlap communities for adjacency expansion.
6. **Buyer-intent proof** (Amazon BSR/review velocity, Etsy sales, CPC): money signal; CPC + transactional modifiers (best/for/near me/vs) weight higher than informational.
7. **Cross-source confirmation gate** (Exploding Topics lesson): require ≥3 independent sources rising (search + social + marketplace/community) before "opportunity"; single-source spike = watchlist. Human/LLM fad filter on top.
8. **Transparent weighted score + completeness** (google-keyword-ai-mcp lesson): publish weights, per-signal subscores, data freshness, missing-provider warnings; never one black-box number.
9. **History DB + diffing** (tubedesk/keyword-monitor lesson): store daily snapshots, score rising/dropped/new suggestions; trend is derivative, need own time series because free tools cap history.
10. **Quota/ToS-safe collectors:** official APIs first (YT Data API, Reddit approved app, PH API), manual/free-tier sampling for Ahrefs/SEMrush/Glimpse/ATP, cache everything, backoff on 429, no ban-evasion/scraping arms race.

Suggested composite (starting weights, tune with outcomes):
`Score = 25% demand growth + 20% demand size (calibrated band) + 20% competition gap + 15% buyer intent (CPC/marketplace) + 10% outlier/social velocity + 10% pain frequency − seasonality/fad penalty`
Gate: cross-source ≥3, else cap at 59/100 "unconfirmed".
