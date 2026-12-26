# Deep Reverse Engineering — Best SEO/Niche Tools (Clean-Room)

Method: public docs, help centers, patents/papers, observable outputs aur industry
knowledge se har tool ka *tareeqa* samjha gaya. Code, UI, branding copy nahi.
Paywall bypass, login scraping, private data nahi. Jo number free data se nahi
ban sakta, woh dashboard mein **estimate / proxy / missing** label ke saath hai.

Honest limit: paid tools ke paas clickstream panels, apna crawler index aur
Google Ads API data hai. Free approximation direction sahi deti hai, exact
number nahi. Isi liye har metric ke saath data label hai: LIVE / ESTIMATE / MISSING.

---

## 1. SEMrush
- **Data source:** clickstream panel (ISP/browser extension partners), Google Ads
  Keyword Planner ranges, apna SERP database, backlink crawler.
- **Volume logic:** Keyword Planner bucket ko clickstream se calibrate karke
  monthly average; country-wise split panel share se.
- **KD% logic:** top-10 SERP domains ki authority (AS), backlinks, content
  quality signals ka weighted model; 0-100, band: 0-14 very easy ... 85-100 hardest.
- **Competitive Density:** paid ads competition 0-1, Ads data se — organic se alag.
- **CPC:** Ads auction average, geo/device split.
- **Intent:** keyword modifiers + SERP type classification (I/C/T/N).
- **Update:** volume monthly, SERP database rolling.
- **Accuracy limit:** low-volume keywords par panel sparse, volume ±50% tak galat ho sakta hai.
- **Free approximation (hamara module):** Google/YouTube suggest depth = demand
  proxy; KD = suggest saturation + generality + commercial density weighted;
  CPC = buyer-word + KD proxy. Label: ESTIMATE.

## 2. Ahrefs
- **Data source:** apna crawler (AhrefsBot), clickstream panel, SERP scraping.
- **KD logic:** top-10 pages ke referring domains ki median par log scale.
  Matlab: rank karne ke liye takreeban kitne referring domains chahiye.
- **DR/UR:** backlink graph par PageRank-jaisa iterative algorithm, log scale 0-100.
- **Traffic Potential:** page ke saare keywords ka traffic jod kar, sirf ek keyword nahi.
- **Parent Topic:** sab se zyada search volume wala keyword jo same page rank kare.
- **Update:** backlink index near-daily, volume monthly.
- **Accuracy limit:** DR manipulate ho sakta hai; volume clickstream bias.
- **Free approximation:** backlinks-needed = KD se derived range; competitor
  authority proxy = GitHub ecosystem + suggest saturation; traffic proxy labelled.

## 3. Moz
- **Data source:** Link Explorer index (apna crawl), clickstream.
- **DA/PA logic:** machine learning model, link graph features se Moz ke apne
  SERP sample par rank predict karta hai. Log scale.
- **Spam Score:** low-quality sites se milte julte signals ka %.
- **Keyword Difficulty:** DA/PA of top results + CTR model.
- **Update:** index monthly-ish.
- **Accuracy limit:** DA Google ranking factor nahi, sirf prediction hai.
- **Free approximation:** authority proxy score + risk/YMYL flags; DA claim nahi karte.

## 4. Exploding Topics
- **Data source:** search trends, social mentions, web mentions aggregation.
- **Logic:** topic growth rate over 5 years, seasonality filter, "exploding"
  jab growth slope sustained ho, spike nahi. Human review layer.
- **Update:** daily scan, curated.
- **Accuracy limit:** early signal noisy; boht se exploding topics paisa nahi dete.
- **Free approximation:** Wikipedia pageviews slope + Hacker News buzz velocity;
  label exploding/growing/regular/cooling. LIVE jahan API mile.

## 5. Jungle Scout / Helium 10
- **Data source:** Amazon BSR (Best Sellers Rank), apna sales estimator model,
  seller panel data.
- **Logic:** BSR -> category-wise sales curve regression; keyword search volume
  Amazon autocomplete + panel; opportunity score = demand / competition.
- **Update:** daily BSR.
- **Accuracy limit:** category curve badalti hai; naye products estimate weak.
- **Free approximation:** product demand proxy = suggest depth + buyer words;
  supply saturation = commercial suggest density. Label ESTIMATE.

## 6. Similarweb
- **Data source:** ISP panel, browser extensions, public signals, ML calibration.
- **Logic:** panel sample ko total population par extrapolate; traffic sources
  classification; geo/device split panel share.
- **Update:** monthly.
- **Accuracy limit:** choti sites par sample boht kam, numbers unreliable.
- **Free approximation:** geo split estimate keyword language/geo words se;
  traffic proxy sirf relative comparison ke liye.

## 7. SpyFu
- **Data source:** SERP + Ads history archive, saalon ka.
- **Logic:** domain ke ranked keywords history se SEO clicks value =
  volume x CTR curve x CPC; competitor overlap matrix.
- **Update:** monthly snapshots.
- **Accuracy limit:** history gaps; value model assumption par hai.
- **Free approximation:** competitor table authority/backlinks/traffic proxy
  labelled; overlap = shared suggest terms.

## 8. AnswerThePublic / AlsoAsked
- **Data source:** Google autocomplete fan-out (who/what/why/how/can + a-z).
- **Logic:** har modifier ke saath suggest query, dedupe, cluster by question type.
- **Update:** live query.
- **Accuracy limit:** suggest = demand ka signal hai, volume nahi.
- **Free approximation:** bilkul yahi method, hamara questions module LIVE suggest.

## 9. BuzzSumo
- **Data source:** social share APIs, web crawl.
- **Logic:** content ke shares/engagement velocity, influencer identification,
  trending score = recent engagement / baseline.
- **Update:** near real-time.
- **Accuracy limit:** platforms ne share counts band kar diye, data partial.
- **Free approximation:** HN buzz + YouTube suggest = social/video intent proxy.

## 10. Ubersuggest
- **Data source:** Google Keyword Planner + clickstream partners.
- **Logic:** volume/CPC Ads data, SEO difficulty = top results DA + backlinks
  model, content ideas = top shared pages.
- **Update:** monthly.
- **Accuracy limit:** free tier limited; difficulty model simple.
- **Free approximation:** hamara KD + CPC proxy + content plan wahi structure.

---

## Dashboard term -> method map
| Term | Source tool method | Hamara signal | Label |
|---|---|---|---|
| Volume proxy | SEMrush clickstream | suggest depth + wiki views | ESTIMATE/LIVE |
| KD% | Ahrefs RD median + SEMrush AS | saturation+generality+density | ESTIMATE |
| CPC | Ads auction | buyer words + KD | ESTIMATE |
| Competitive Density | SEMrush Ads | commercial suggest ratio | ESTIMATE |
| Intent | SEMrush classifier | modifier rules | RULE |
| Trend | Exploding Topics slope | wiki pageviews + HN | LIVE/MISSING |
| Geo split | Similarweb panel | geo words + language | ESTIMATE |
| Backlinks needed | Ahrefs KD | KD derived range | ESTIMATE |
| Authority proxy | Moz DA model | GitHub + saturation | ESTIMATE |
| Questions | AnswerThePublic fan-out | live autocomplete | LIVE |
| Social buzz | BuzzSumo velocity | HN + YouTube suggest | LIVE proxy |
| Product demand | Jungle Scout BSR curve | suggest + buyer density | ESTIMATE |
| Competitor traffic | SpyFu clicks value | relative proxy | ESTIMATE |

## Weights (hamara overall niche score)
Demand 15, Buyer intent 15, Monetization 15, Trend 10, Content gap 10,
Skill fit 10, Competition inverse 10, KD inverse 5, Geo fit 5, Risk inverse 5.
Confidence interval data quality se: zyada LIVE sources = narrow interval.
