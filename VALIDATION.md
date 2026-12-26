# Validation Matrix — 2026-12-26
Real network test, tool ke apne analyze() function se. Suggest = Google Suggest live (US), relevance filter ke baad.

## Keywords
| Keyword | Google sug | YT sug | Demand | Volume band | KD band | CPC band | Intent | Verdict |
|---|---|---|---|---|---|---|---|---|
| seo | 15 | 15 | 85 | 100,000+/mo | 70–100% | $1.42–$7.79 | General | PASS bara keyword, bara band |
| bakery website design | 12 | 1 | 37 | 100–1,000/mo | 46–76% | $1.02–$5.61 | General | PASS long-tail chota band |
| web designer multan | 7 | 0 | 28 | 100–1,000/mo | 38–68% | $0.92–$5.04 | General | PASS local chota |
| plumber near me | 15 | 5 | 40 | 1,000–10,000/mo | 51–81% | $1.31–$7.19 | Transactional | PASS intent sahi |
| best ai tools | 15 | 15 | 46 | 1,000–10,000/mo | 50–80% | $1.28–$7.06 | Commercial | PASS intent sahi |
| xyzqw obscure zzzterm | 4 (irrelevant, filter se 0) | 0 | 15 | 0–100/mo | 32–62% | $0.94–$5.17 | General | PASS obscure sab se neeche |

Ordering: seo (85) >> best ai tools (46) > plumber (40) > bakery (37) > multan (28) > obscure (15). PASS
Pehle obscure 25 tha (irrelevant suggestions gin raha tha), relevance filter ke baad 15. seo pehle 10k-100k tha, single-word calibration ke baad 100k+.
Confidence kabhi High nahi, Medium/Low hi. Questions sirf question-word + keyword token wale.

## Ranked sites (Site Analyzer sources)
| Site | DNS-over-HTTPS | Direct HTML fetch (server test) | Sitemap proxy | RDAP |
|---|---|---|---|---|
| wikipedia.org | PASS 208.80.153.224 | PASS 119,992 bytes | NO DATA (proxy) | rdap.org 404, NO DATA label |
| ahrefs.com | PASS 172.66.0.4 | PASS 966,717 bytes | PASS 8 loc (allorigins) | Verisign RDAP endpoint lagaya |
| semrush.com | PASS 34.120.45.191 | PASS 177,525 bytes | NO DATA (proxy) | Verisign RDAP endpoint lagaya |
| zawar.me | PASS 216.198.79.1 | PASS 113,263 bytes | proxy slow/fail, NO DATA label | .me RDAP NO DATA label |

Sach: browser mein direct fetch CORS se block hota hai, is liye proxy fallback (allorigins, codetabs, corsproxy) + DNS + RDAP + PageSpeed API lagaye. Jo source fail ho wahan NO DATA, fake number nahi. GSC sirf owner CSV import se LIVE REAL.
