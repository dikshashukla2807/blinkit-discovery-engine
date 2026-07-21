"""Generate PM-style insights per theme — problems only, no feature ideas."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from app.core.config import ANALYZED_PATH, BUSINESS_METRIC, INSIGHTS_PATH, THEMES_PATH


def _segment_mix(reviews: list[dict[str, Any]]) -> list[str]:
    c: Counter[str] = Counter()
    for r in reviews:
        for s in r.get("inferred_segments") or []:
            c[s] += 1
    return [name for name, _ in c.most_common(5)]


def _contradictions(theme_reviews: list[dict[str, Any]], all_reviews: list[dict[str, Any]]) -> tuple[list[str], list[dict[str, Any]]]:
    """Find reviews that contradict the dominant negative framing of a theme."""
    keywords = []
    blob = " ".join((r.get("cleaned_text") or "")[:120] for r in theme_reviews[:30]).lower()
    if "discover" in blob or "recommend" in blob:
        keywords = ["discovered", "worked well", "will do again", "search worked"]
    elif "price" in blob:
        keywords = ["competitive", "discount", "value holds"]
    elif "trust" in blob:
        keywords = ["authenticity are clear", "found what i needed"]
    else:
        keywords = ["discovered", "worked well", "competitive"]

    contradicting = []
    for r in all_reviews:
        text = (r.get("cleaned_text") or "").lower()
        if r.get("sentiment") == "positive" and any(k in text for k in keywords):
            contradicting.append(
                {
                    "review_id": r.get("review_id"),
                    "source": r.get("source"),
                    "text": r.get("cleaned_text"),
                    "rating": r.get("rating"),
                }
            )
        if len(contradicting) >= 3:
            break

    statements = []
    if contradicting:
        statements.append(
            "Some users report successful discovery or acceptable value in adjacent categories, "
            "suggesting barriers are not universal."
        )
    else:
        statements.append("Limited contradicting evidence found in the current corpus for this theme.")
    return statements, contradicting


def insight_from_theme(theme: dict[str, Any], reviews: list[dict[str, Any]]) -> dict[str, Any]:
    theme_reviews = [r for r in reviews if r.get("theme_id") == theme["theme_id"]]
    segments = _segment_mix(theme_reviews)
    contradictions, contradicting_evidence = _contradictions(theme_reviews, reviews)
    root = theme.get("root_causes") or []
    what = (
        f"Across {theme['frequency']} reviews, users describe a recurring problem pattern "
        f"labeled as '{theme['title']}'. Dominant keywords: {', '.join(theme.get('problem_keywords', [])[:5])}."
    )
    why = (
        "; ".join(root)
        if root
        else "Root causes are ambiguous from secondary feedback alone."
    )
    business = (
        f"Likely suppresses {BUSINESS_METRIC} by keeping baskets concentrated in familiar categories."
    )
    questions = [
        f"How often do users encountering '{theme['title']}' abandon cross-category consideration?",
        "Is this barrier situational (time pressure) or structural (information / assortment)?",
        "Which segment experiences this most acutely in primary research?",
    ]
    return {
        "insight_id": f"insight_{theme['theme_id']}",
        "theme_id": theme["theme_id"],
        "title": theme["title"],
        "what_is_happening": what,
        "why_it_is_happening": why,
        "who_experiences_it": segments,
        "evidence": theme.get("representative_reviews", []),
        "contradictions": contradictions,
        "business_impact": business,
        "research_gaps": [
            "Secondary reviews cannot measure true category penetration intent.",
            "Geographic assortment differences are under-specified in public feedback.",
            "We lack linked order histories to validate stated vs actual exploration.",
        ],
        "problem_summary": what,
        "evidence_count": theme.get("evidence_count", 0),
        "frequency": theme.get("frequency", 0),
        "severity": theme.get("severity", 0),
        "confidence": theme.get("confidence", 0),
        "affected_segments": segments,
        "possible_root_causes": root,
        "questions_requiring_validation": questions,
        "contradicting_evidence": contradicting_evidence,
    }


def run_insights(
    themes_path: Path | None = None,
    reviews_path: Path | None = None,
    output_path: Path | None = None,
) -> list[dict[str, Any]]:
    themes = json.loads((themes_path or THEMES_PATH).read_text(encoding="utf-8"))
    reviews = json.loads((reviews_path or ANALYZED_PATH).read_text(encoding="utf-8"))
    insights = [insight_from_theme(t, reviews) for t in themes]
    out = output_path or INSIGHTS_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(insights, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[insights] Generated {len(insights)} insight cards -> {out}")
    return insights
