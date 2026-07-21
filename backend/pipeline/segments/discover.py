"""Infer user segments from review content and summarize behaviours."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from app.core.config import ANALYZED_PATH, SEGMENTS_PATH


def _top_frustrations(reviews: list[dict[str, Any]]) -> list[str]:
    c: Counter[str] = Counter()
    for r in reviews:
        if r.get("sentiment") != "negative" and (r.get("rating") or 5) > 2:
            continue
        if r.get("price_mentions"):
            c["Price / fee friction"] += 1
        if r.get("trust_mentions"):
            c["Trust / information gaps"] += 1
        if r.get("discovery_mentions"):
            c["Hard to discover new categories"] += 1
        if r.get("search_mentions"):
            c["Search requires prior knowledge"] += 1
        if r.get("delivery_mentions"):
            c["Delivery / fulfillment issues"] += 1
        if r.get("habit_phrases"):
            c["Stuck in reorder habit loops"] += 1
        text = (r.get("cleaned_text") or "").lower()
        if "stock" in text or "unavailable" in text:
            c["Out of stock in new categories"] += 1
    return [k for k, _ in c.most_common(5)] or ["No dominant frustration tagged"]


def _discovery_behaviour(reviews: list[dict[str, Any]]) -> str:
    n = max(len(reviews), 1)
    disc = sum(1 for r in reviews if r.get("discovery_mentions")) / n
    rec = sum(1 for r in reviews if r.get("recommendation_mentions")) / n
    search = sum(1 for r in reviews if r.get("search_mentions")) / n
    if search >= disc and search >= rec:
        return "Primarily search-led; exploration depends on knowing product names already."
    if rec >= disc:
        return "Influenced by recommendations/carousels, which currently reinforce known categories."
    if disc > 0.2:
        return "Actively talks about discovery but reports friction finding adjacent categories."
    return "Low explicit discovery behaviour; shopping appears mission-driven."


def _shopping_behaviour(reviews: list[dict[str, Any]]) -> str:
    n = max(len(reviews), 1)
    habit = sum(1 for r in reviews if r.get("habit_phrases")) / n
    explore = sum(1 for r in reviews if r.get("shopping_intent") == "explore") / n
    repeat = sum(1 for r in reviews if r.get("shopping_intent") == "repeat") / n
    if habit > 0.25 or repeat > 0.35:
        return "Strong repeat / habit orientation around a narrow set of categories."
    if explore > 0.2:
        return "Shows conditional willingness to experiment when trust, price, or info conditions are met."
    return "Mixed behaviour — situational browsing without consistent cross-category expansion."


def _willingness(reviews: list[dict[str, Any]]) -> str:
    n = max(len(reviews), 1)
    explore = sum(1 for r in reviews if r.get("shopping_intent") == "explore") / n
    positive_explore = sum(
        1
        for r in reviews
        if r.get("shopping_intent") == "explore" and r.get("sentiment") in {"positive", "neutral"}
    ) / n
    if explore > 0.25 or positive_explore > 0.15:
        return "High"
    if explore > 0.1:
        return "Medium"
    return "Low"


def discover_segments(reviews: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_seg: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in reviews:
        for s in r.get("inferred_segments") or ["General shoppers"]:
            by_seg[s].append(r)

    cards = []
    for name, segs_reviews in sorted(by_seg.items(), key=lambda x: -len(x[1])):
        frus = _top_frustrations(segs_reviews)
        willingness = _willingness(segs_reviews)
        opp_hints = []
        if willingness in {"High", "Medium"}:
            opp_hints.append(
                "Segment shows conditional openness to new categories — validate triggers in interviews."
            )
        if any("Trust" in f for f in frus):
            opp_hints.append(
                "Trust/information gaps appear to gate category trial for this segment."
            )
        if any("Price" in f for f in frus):
            opp_hints.append(
                "Economic thresholds may determine whether exploration converts to first purchase."
            )
        if not opp_hints:
            opp_hints.append(
                "Opportunity clarity is low — prioritize qualitative research before metric bets."
            )

        reps = segs_reviews[:4]
        cards.append(
            {
                "segment_id": name.lower().replace(" ", "_").replace("-", "_"),
                "name": name,
                "size": len(segs_reviews),
                "top_frustrations": frus,
                "discovery_behaviour": _discovery_behaviour(segs_reviews),
                "shopping_behaviour": _shopping_behaviour(segs_reviews),
                "pain_points": frus,
                "opportunities": opp_hints,
                "willingness_to_experiment": willingness,
                "evidence_reviews": [
                    {
                        "review_id": r.get("review_id"),
                        "source": r.get("source"),
                        "text": r.get("cleaned_text"),
                        "rating": r.get("rating"),
                    }
                    for r in reps
                ],
            }
        )
    return cards


def run_segments(
    input_path: Path | None = None,
    output_path: Path | None = None,
) -> list[dict[str, Any]]:
    reviews = json.loads((input_path or ANALYZED_PATH).read_text(encoding="utf-8"))
    segments = discover_segments(reviews)
    out = output_path or SEGMENTS_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(segments, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[segments] Inferred {len(segments)} segments -> {out}")
    return segments
