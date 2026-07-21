"""Per-review AI/NLP feature extraction for PM research signals."""
from __future__ import annotations

import re
from typing import Any

CATEGORIES = {
    "grocery": ["grocery", "groceries", "vegetables", "fruits", "staples"],
    "snacks": ["snack", "snacks", "chips", "maggi", "namkeen", "chocolates"],
    "personal care": ["personal care", "shampoo", "soap", "toothpaste", "skincare"],
    "pet care": ["pet care", "pet food", "pet litter", "dog", "cat", "pet treats"],
    "baby products": ["baby", "diaper", "wipes", "formula", "baby care"],
    "household": ["household", "cleaner", "detergent", "cleaning"],
    "beauty": ["beauty", "makeup", "cosmetics"],
    "health": ["health", "supplement", "protein", "medicine", "wellness"],
    "beverages": ["beverage", "beverages", "coffee", "tea", "juice", "cola"],
    "dairy": ["milk", "dairy", "curd", "cheese", "paneer", "eggs", "bread"],
}

PRODUCT_TERMS = [
    "milk", "bread", "eggs", "chips", "shampoo", "wipes", "litter", "formula",
    "detergent", "maggi", "protein", "toothpaste", "diaper", "treats",
]

HABIT_PATTERNS = [
    r"\balways order\b",
    r"\bsame (grocery|list|items|order|brand)\b",
    r"\bevery (week|month|time)\b",
    r"\breorder\b",
    r"\bhabit\b",
    r"\bstick to\b",
    r"\bregular list\b",
    r"\bmental checklist\b",
    r"\brepeat purchase",
]

POSITIVE = {
    "great", "love", "excellent", "amazing", "fast", "helpful", "good", "works",
    "convenient", "discovered", "competitive", "reliable",
}
NEGATIVE = {
    "bad", "hate", "terrible", "awful", "slow", "crash", "frustrating", "never",
    "unavailable", "weak", "cluttered", "miss", "cancelled", "expensive", "higher",
    "don't", "dont", "hard", "can't", "cannot", "out of stock",
}


def _contains_any(text: str, keywords: list[str]) -> bool:
    return any(k in text for k in keywords)


def extract_sentiment(text: str, rating: float | None) -> str:
    if rating is not None:
        if rating >= 4:
            return "positive"
        if rating <= 2:
            return "negative"
    tokens = set(re.findall(r"[a-z']+", text.lower()))
    pos = len(tokens & POSITIVE)
    neg = len(tokens & NEGATIVE)
    if pos > neg + 1:
        return "positive"
    if neg > pos:
        return "negative"
    return "neutral"


def extract_emotion(text: str, sentiment: str) -> str:
    t = text.lower()
    if any(w in t for w in ("frustrat", "angry", "hate", "worst")):
        return "frustration"
    if any(w in t for w in ("worry", "trust", "afraid", "risk", "authenticity")):
        return "anxiety"
    if any(w in t for w in ("confus", "overwhelm", "clutter", "decision fatigue", "too many")):
        return "confusion"
    if any(w in t for w in ("love", "great", "happy", "helpful")):
        return "delight"
    if sentiment == "negative":
        return "disappointment"
    if sentiment == "positive":
        return "satisfaction"
    return "neutral"


def extract_urgency(text: str) -> str:
    t = text.lower()
    if any(w in t for w in ("always", "every time", "months", "repeatedly", "keeps")):
        return "high"
    if any(w in t for w in ("sometimes", "occasionally", "tried once")):
        return "medium"
    return "low"


def extract_shopping_intent(text: str) -> str:
    t = text.lower()
    if any(w in t for w in ("will try", "willing to", "consider", "might need", "open to")):
        return "explore"
    if any(w in t for w in ("reorder", "same", "always order", "stick to", "regular")):
        return "repeat"
    if any(w in t for w in ("cancelled", "drop", "won't try", "went back")):
        return "abandon"
    return "browse"


def extract_categories(text: str) -> list[str]:
    t = text.lower()
    found = []
    for cat, kws in CATEGORIES.items():
        if _contains_any(t, kws):
            found.append(cat)
    return found


def extract_products(text: str) -> list[str]:
    t = text.lower()
    return [p for p in PRODUCT_TERMS if p in t]


def extract_habit_phrases(text: str) -> list[str]:
    t = text.lower()
    hits = []
    for pat in HABIT_PATTERNS:
        m = re.search(pat, t)
        if m:
            hits.append(m.group(0))
    return hits


SEGMENT_RULES: list[tuple[str, list[str]]] = [
    ("Students", ["student", "hostel", "maggi", "salary week", "chips"]),
    ("Working Professionals", ["working professional", "weekdays", "lunch", "office", "rush"]),
    ("Families", ["family", "flatmates", "household"]),
    ("Parents", ["parent", "baby", "diaper", "formula", "wipes"]),
    ("Pet Owners", ["pet", "dog", "cat", "litter", "pet food", "pet treats"]),
    ("Budget-conscious users", ["budget", "discount", "expensive", "compare", "mrp", "delivery fee"]),
    ("Heavy shoppers", ["heavy shopper", "across grocery", "monthly", "full"]),
    ("Occasional shoppers", ["occasional", "sometimes", "when i open"]),
    ("Health-conscious users", ["health", "protein", "supplement", "wellness"]),
    ("New users", ["new parent", "new user", "didn't know", "first"]),
    ("Frequent users", ["every week", "every month", "reorder", "loyal", "always order", "frequent"]),
]


def infer_segments(text: str) -> list[str]:
    t = text.lower()
    segs = [name for name, kws in SEGMENT_RULES if _contains_any(t, kws)]
    return segs or ["General shoppers"]


def analyze_review(rec: dict[str, Any]) -> dict[str, Any]:
    text = rec.get("cleaned_text") or rec.get("review_text") or ""
    rating = rec.get("rating")
    sentiment = extract_sentiment(text, rating if rating is None else float(rating))
    out = dict(rec)
    out.update(
        {
            "sentiment": sentiment,
            "emotion": extract_emotion(text, sentiment),
            "urgency": extract_urgency(text),
            "shopping_intent": extract_shopping_intent(text),
            "mentioned_products": extract_products(text),
            "mentioned_categories": extract_categories(text),
            "delivery_mentions": _contains_any(
                text.lower(), ["delivery", "delivered", "slot", "10 minute", "late night", "cancelled"]
            ),
            "price_mentions": _contains_any(
                text.lower(), ["price", "pricing", "mrp", "expensive", "discount", "fee", "surge", "cost"]
            ),
            "discovery_mentions": _contains_any(
                text.lower(), ["discover", "discovery", "browse", "explore", "find new", "didn't know"]
            ),
            "recommendation_mentions": _contains_any(
                text.lower(), ["recommend", "suggestion", "suggested", "carousel", "for you"]
            ),
            "search_mentions": _contains_any(text.lower(), ["search", "searching", "find"]),
            "trust_mentions": _contains_any(
                text.lower(), ["trust", "authenticity", "authentic", "expiry", "brand", "return", "cold chain"]
            ),
            "habit_phrases": extract_habit_phrases(text),
            "inferred_segments": infer_segments(text),
        }
    )
    return out
