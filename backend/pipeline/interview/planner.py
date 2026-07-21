"""Interview planner for primary research — hypotheses, questions, risks, unknowns."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.config import INTERVIEW_PATH, OPPORTUNITIES_PATH, QUESTIONS_PATH, SEGMENTS_PATH, THEMES_PATH


def build_interview_plan(
    themes: list[dict[str, Any]],
    opportunities: list[dict[str, Any]],
    segments: list[dict[str, Any]],
    questions: list[dict[str, Any]],
) -> dict[str, Any]:
    top_themes = themes[:5]
    willing = [s["name"] for s in segments if s.get("willingness_to_experiment") in {"High", "Medium"}]
    target = willing or [s["name"] for s in segments[:4]]

    hypotheses = [
        "Users fail to buy new categories primarily because of habit/time compression, not because assortment is universally unknown.",
        "Trust and information gaps disproportionately block baby, pet, and personal care trial versus snacks/beverages.",
        "Recommendations currently optimize for repeat affinity and under-expose cross-category adjacency.",
        "Economic thresholds (item price + delivery fee) make exploratory mini-baskets unattractive.",
        "Willingness to experiment is concentrated in specific life-context segments (parents, pet owners, health-conscious) and is conditional.",
    ]
    # merge theme-linked hypotheses
    for t in top_themes[:3]:
        hypotheses.append(
            f"The problem pattern '{t['title']}' is a material driver of suppressed new-category purchase rate."
        )

    validation_qs = []
    for q in questions:
        validation_qs.extend(q.get("open_gaps") or [])
    for o in opportunities[:5]:
        validation_qs.extend(o.get("research_questions") or [])
    # dedupe preserve order
    seen = set()
    validation_qs = [x for x in validation_qs if not (x in seen or seen.add(x))]

    interview_questions = [
        "Walk me through your last Blinkit order — what did you open the app to accomplish?",
        "When was the last time you bought something from a category you rarely buy on Blinkit? What triggered it?",
        "Which categories do you consider 'for Blinkit' vs 'not for Blinkit'? Why?",
        "What would you need to know before buying baby/pet/personal care for the first time here?",
        "How do you usually find products you didn't plan to buy?",
        "Tell me about a time you considered a new category but didn't complete the purchase.",
        "How do price and delivery fee change your willingness to try something new in a small basket?",
        "If recommendations showed items from a new category, what would make that helpful vs annoying?",
        "How does your reorder/favorites list shape what you notice in the app?",
        "Whose opinion (friends, reviews, brand site) matters before you try a sensitive category?",
    ]

    assumptions = [
        "Public app reviews and Reddit posts are directionally representative of MAC exploration barriers.",
        "Inferred segments from language approximate real behavioural segments.",
        "Stated barriers in reviews map to actual checkout drop-offs (unvalidated).",
        "Theme clusters correspond to distinct problem mechanisms rather than wording variants.",
    ]

    risks = [
        "Secondary data over-indexes vocal complainers and under-represents silent satisfied habitual users.",
        "Platform mix (Play/App/Reddit) may not match Blinkit's true geo/demographic mix.",
        "Interview bias toward articulate urban users if recruitment is convenience-based.",
        "Conflating Zepto/Instamart frustrations with Blinkit-specific issues in Reddit threads.",
        "Jumping to solutions before sequencing barriers across the decision journey.",
    ]

    unknowns = [
        "True % of MACs with zero new-category purchases month-over-month (needs internal analytics).",
        "Category-level conversion funnels from impression → PDP → purchase for non-core categories.",
        "Role of dark stores' assortment differences by micro-geography.",
        "Whether life events create temporary windows of high exploration propensity.",
        "Interaction between subscription/reorder features and exploration suppression.",
    ]

    return {
        "top_hypotheses": hypotheses[:8],
        "questions_requiring_validation": validation_qs[:12],
        "suggested_interview_questions": interview_questions,
        "possible_assumptions": assumptions,
        "risks": risks,
        "unknowns": unknowns,
        "target_segments": target,
    }


def run_interview_planner(
    themes_path: Path | None = None,
    opportunities_path: Path | None = None,
    segments_path: Path | None = None,
    questions_path: Path | None = None,
    output_path: Path | None = None,
) -> dict[str, Any]:
    themes = json.loads((themes_path or THEMES_PATH).read_text(encoding="utf-8"))
    opportunities = json.loads((opportunities_path or OPPORTUNITIES_PATH).read_text(encoding="utf-8"))
    segments = json.loads((segments_path or SEGMENTS_PATH).read_text(encoding="utf-8"))
    questions = json.loads((questions_path or QUESTIONS_PATH).read_text(encoding="utf-8"))
    plan = build_interview_plan(themes, opportunities, segments, questions)
    out = output_path or INTERVIEW_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[interview] Planner written -> {out}")
    return plan
