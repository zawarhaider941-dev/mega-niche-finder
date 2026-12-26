"""Monetization estimator (Jungle Scout/Helium10/SpyFu style, clean-room).

Paid method studied: Jungle Scout/Helium10 estimate Amazon sales/revenue
from rank + price; SpyFu estimates competitor ad spend from CPC x clicks.
We estimate ticket quality from declared price anchors in money_path,
recurring revenue words, and buyer-intent words in mined questions.
No sales volume is claimed.
"""
import re

def _clamp(x, lo=0, hi=100):
    return max(lo, min(hi, x))

def parse_price_anchors(text):
    anchors = []
    for m in re.finditer(r"(Rs|PKR|\$)\s?([\d,]+(?:\.\d+)?)(?:\s?-\s?([\d,]+(?:\.\d+)?))?\s?(k)?", text or "", re.I):
        val = float((m.group(3) or m.group(2)).replace(",", ""))
        if m.group(4):
            val *= 1000
        if m.group(1).lower() in ("rs", "pkr"):
            val = val / 280.0  # rough PKR->USD for comparison only, labelled
        anchors.append(round(val, 2))
    return anchors

def monetization(niche, live):
    anchors = parse_price_anchors(niche.get("money_path", ""))
    ticket = _clamp(max(anchors) / 6) if anchors else 30  # $600 ticket -> 100
    recurring = 20 if re.search(r"/mo|monthly|per month|weekly|subscription|retainer",
                                 niche.get("money_path", ""), re.I) else 0
    q = (live.get("question_mining") or {}).get("value")
    q = q if isinstance(q, dict) else {}
    buyer = (q.get("buyer_ratio") or 0) * 100
    est = niche["estimates"]["monetization"]
    score = 0.45 * est + 0.30 * ticket + 0.10 * recurring + 0.15 * max(buyer, niche["estimates"]["buyer_intent"] * 0.6)
    return {"score": round(_clamp(score), 1),
            "price_anchors_usd_equiv": anchors,
            "recurring_signal": bool(recurring),
            "basis": "estimate: analyst monetization + ticket anchors (PKR/280) + recurring + buyer words"}
