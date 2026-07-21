"""Build Overview aggregates for the PM dashboard."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from app.core.config import (
    ANALYZED_PATH,
    OPPORTUNITIES_PATH,
    OVERVIEW_PATH,
    QUESTIONS_PATH,
    SEGMENTS_PATH,
    THEMES_PATH,
)


def build_overview(
    reviews: list[dict[str, Any]],
    themes: list[dict[str, Any]],
    opportunities: list[dict[str, Any]],
    segments: list[dict[str, Any]],
    questions: list[dict[str, Any]],
) -> dict[str, Any]:
    source_counts = Counter(r.get("source") for r in reviews)
    sentiment_counts = Counter(r.get("sentiment") for r in reviews)

    barriers = []
    for t in themes:
        title_l = t["title"].lower()
        if any(k in title_l for k in ("discover", "awareness", "trust", "search", "habit", "price", "recommend", "choice")):
            barriers.append(
                {
                    "theme": t["title"],
                    "frequency": t["frequency"],
                    "severity": t["severity"],
                    "confidence": t["confidence"],
                }
            )
    barriers = barriers[:8] or [
        {"theme": t["title"], "frequency": t["frequency"], "severity": t["severity"], "confidence": t["confidence"]}
        for t in themes[:6]
    ]

    habit_reviews = [r for r in reviews if r.get("habit_phrases")]
    habit_insights = [
        {
            "label": "Reviews with habit language",
            "value": len(habit_reviews),
            "share": round(len(habit_reviews) / max(len(reviews), 1), 3),
        },
        {
            "label": "Repeat shopping intent",
            "value": sum(1 for r in reviews if r.get("shopping_intent") == "repeat"),
            "share": round(
                sum(1 for r in reviews if r.get("shopping_intent") == "repeat") / max(len(reviews), 1), 3
            ),
        },
        {
            "label": "Explore shopping intent",
            "value": sum(1 for r in reviews if r.get("shopping_intent") == "explore"),
            "share": round(
                sum(1 for r in reviews if r.get("shopping_intent") == "explore") / max(len(reviews), 1), 3
            ),
        },
    ]

    # Confidence heatmap: themes x segments (share of theme evidence in segment)
    heatmap = []
    top_themes = themes[:8]
    top_segments = segments[:8]
    for t in top_themes:
        row = {"theme": t["title"], "theme_id": t["theme_id"]}
        theme_revs = [r for r in reviews if r.get("theme_id") == t["theme_id"]]
        for s in top_segments:
            name = s["name"]
            if not theme_revs:
                row[name] = 0
            else:
                hit = sum(1 for r in theme_revs if name in (r.get("inferred_segments") or []))
                row[name] = round(hit / len(theme_revs), 3)
        heatmap.append(row)

    return {
        "total_reviews": len(reviews),
        "total_themes": len(themes),
        "total_opportunities": len(opportunities),
        "total_segments": len(segments),
        "source_breakdown": dict(source_counts),
        "sentiment_breakdown": dict(sentiment_counts),
        "top_problems": [
            {
                "title": t["title"],
                "frequency": t["frequency"],
                "severity": t["severity"],
                "confidence": t["confidence"],
                "theme_id": t["theme_id"],
            }
            for t in themes[:6]
        ],
        "top_opportunities": [
            {
                "opportunity_id": o["opportunity_id"],
                "statement": o["opportunity_statement"],
                "confidence": o["confidence_score"],
                "impact": o["estimated_impact"],
                "segments": o["affected_user_segment"],
            }
            for o in opportunities[:6]
        ],
        "category_discovery_barriers": barriers,
        "shopping_habit_insights": habit_insights,
        "user_segments": [
            {
                "name": s["name"],
                "size": s["size"],
                "willingness_to_experiment": s["willingness_to_experiment"],
            }
            for s in segments
        ],
        "confidence_heatmap": heatmap,
        "product_questions_preview": [
            {"question_id": q["question_id"], "question": q["question"], "confidence": q["confidence"]}
            for q in questions
        ],
        "business_goal": (
            "Increase % of Monthly Active Customers who purchase from at least one NEW category every month"
        ),
    }


def run_overview(
    reviews_path: Path | None = None,
    themes_path: Path | None = None,
    opportunities_path: Path | None = None,
    segments_path: Path | None = None,
    questions_path: Path | None = None,
    output_path: Path | None = None,
) -> dict[str, Any]:
    reviews = json.loads((reviews_path or ANALYZED_PATH).read_text(encoding="utf-8"))
    themes = json.loads((themes_path or THEMES_PATH).read_text(encoding="utf-8"))
    opportunities = json.loads((opportunities_path or OPPORTUNITIES_PATH).read_text(encoding="utf-8"))
    segments = json.loads((segments_path or SEGMENTS_PATH).read_text(encoding="utf-8"))
    questions = json.loads((questions_path or QUESTIONS_PATH).read_text(encoding="utf-8"))
    overview = build_overview(reviews, themes, opportunities, segments, questions)
    out = output_path or OVERVIEW_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(overview, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[overview] Dashboard overview written -> {out}")
    return overview
