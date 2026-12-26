"""Content gap / question miner (AnswerThePublic style, clean-room).

Paid method studied: fan a seed through autocomplete with question words,
prepositions and comparisons, group by intent. We do the same with public
Google/YouTube suggest endpoints (low rate) and classify buyer intent words.
Autocomplete breadth is not search volume.
"""
BUYER_WORDS = ("cost", "price", "pricing", "buy", "best", "near me", "hire",
               "service", "services", "company", "agency", "cheap", "affordable",
               "quote", "order", "book", "package", "rate", "charges")
QUESTION_PREFIXES = ("how", "what", "why", "best", "cost of")

def classify_questions(questions):
    qs = sorted(set(q.strip().lower() for q in questions if q and q.strip()))
    buyer = [q for q in qs if any(w in q for w in BUYER_WORDS)]
    return {"total_unique": len(qs), "buyer_questions": buyer,
            "buyer_ratio": round(len(buyer) / len(qs), 3) if qs else 0}

def content_gap(niche, live):
    q = (live.get("question_mining") or {}).get("value")
    q = q if isinstance(q, dict) else {}
    total = q.get("total_unique", 0)
    buyer_ratio = q.get("buyer_ratio", 0)
    est = niche["estimates"]["content_gap"]
    if total:
        mined = min(100, total * 2.2)          # breadth of unanswered angles
        score = 0.5 * est + 0.35 * mined + 0.15 * (buyer_ratio * 100)
        basis = "live question mining + analyst estimate"
    else:
        score = est
        basis = "analyst estimate only (question mining missing)"
    return {"score": round(max(0, min(100, score)), 1),
            "questions_found": total, "buyer_ratio": buyer_ratio,
            "sample_buyer_questions": (q.get("buyer_questions") or [])[:5],
            "basis": basis}
