"""
Opportunity discovery — PRODUCT OPPORTUNITIES only.

Rules:
- State the opportunity space / unmet condition
- Never suggest features, UX changes, or solutions
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.config import (
    ANALYZED_PATH,
    BUSINESS_METRIC,
    OPPORTUNITIES_PATH,
    SEGMENTS_PATH,
    THEMES_PATH,
)


def _impact_label(frequency: int, severity: float, willingness_segments: list[str]) -> str:
    score = frequency * severity
    if score > 400 or (severity > 0.45 and frequency > 200):
        base = "High"
    elif score > 150:
        base = "Medium"
    else:
        base = "Low-Medium"
    if willingness_segments:
        return f"{base} — adjacent demand likely among {', '.join(willingness_segments[:2])}"
    return base


def opportunities_from_artifacts(
    themes: list[dict[str, Any]],
    segments: list[dict[str, Any]],
    reviews: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    willing = [s["name"] for s in segments if s.get("willingness_to_experiment") in {"High", "Medium"}]
    opps: list[dict[str, Any]] = []

    # Derive opportunities from top themes — problem/opportunity framing only
    for i, theme in enumerate(themes[:10]):
        theme_reviews = [r for r in reviews if r.get("theme_id") == theme["theme_id"]]
        seg_counter: dict[str, int] = {}
        for r in theme_reviews:
            for s in r.get("inferred_segments") or []:
                seg_counter[s] = seg_counter.get(s, 0) + 1
        affected = sorted(seg_counter, key=seg_counter.get, reverse=True)[:4]  # type: ignore[arg-type]
        if not affected:
            affected = willing[:3] or ["General shoppers"]

        title_l = theme["title"].lower()
        if "habit" in title_l or "repeat" in title_l:
            statement = (
                "Opportunity to understand and interrupt category lock-in created by reorder habits "
                "without assuming a specific intervention."
            )
            why = (
                "Evidence shows users complete missions via habitual lists and exit before adjacent "
                "category consideration occurs."
            )
            root = "Habit-driven mission completion crowds out exploration time/attention."
        elif "trust" in title_l:
            statement = (
                "Opportunity to reduce uncertainty that blocks first-time purchases in sensitive "
                "categories (baby, pet, personal care)."
            )
            why = (
                "Users explicitly withhold trial until authenticity, expiry, brand, or guidance signals "
                "feel sufficient."
            )
            root = "Information asymmetry vs grocery categories raises perceived risk of trial."
        elif "price" in title_l or "pricing" in title_l:
            statement = (
                "Opportunity to address economic thresholds that make small exploratory baskets "
                "unattractive relative to core grocery baskets."
            )
            why = (
                "Price/fee comparisons cause users to drop non-grocery items and remain in known categories."
            )
            root = "Perceived value of new-category SKUs fails users' comparison benchmarks."
        elif "search" in title_l:
            statement = (
                "Opportunity to support users who cannot name products yet but want to evaluate "
                "a new category."
            )
            why = "Search currently appears to reward known-item intent over category learning intent."
            root = "Discovery depends on prior product knowledge that new-category shoppers lack."
        elif "recommend" in title_l:
            statement = (
                "Opportunity to examine whether recommendation systems systematically under-surface "
                "cross-category adjacency."
            )
            why = "Users report recommendations reinforcing already-purchased categories (e.g., snacks)."
            root = "Affinity loops optimize for repeat likelihood over category expansion."
        elif "discover" in title_l or "awareness" in title_l:
            statement = (
                "Opportunity to close category awareness gaps — users do not know Blinkit is a "
                "credible option beyond grocery/snacks."
            )
            why = "Multiple reviews cite learning about pet/baby/personal care only via friends or chance."
            root = "Mental model of Blinkit remains 'grocery/quick snacks' for a large cohort."
        elif "stock" in title_l or "delivery" in title_l:
            statement = (
                "Opportunity to understand how fulfillment reliability in non-core categories "
                "shapes future exploration willingness."
            )
            why = "Failed or unavailable new-category attempts push users back to grocery-only behaviour."
            root = "Negative first experiences in adjacent categories teach avoidance."
        elif "choice" in title_l or "decision" in title_l:
            statement = (
                "Opportunity to investigate cognitive load as a hidden tax on category exploration."
            )
            why = "Users report decision fatigue within core aisles leaving no capacity to open new ones."
            root = "Attention is exhausted before cross-category consideration begins."
        else:
            statement = (
                f"Opportunity to investigate the unmet need underneath '{theme['title']}' as a "
                f"driver of limited new-category purchasing."
            )
            why = (
                f"Theme appears in {theme['frequency']} reviews with severity {theme['severity']} "
                f"and is linked to suppressed exploration signals."
            )
            root = (theme.get("root_causes") or ["Unvalidated root cause"])[0]

        evidence = theme.get("representative_reviews") or []
        conf = round(min(0.95, 0.4 + theme.get("confidence", 0.5) * 0.5 + min(0.2, theme["frequency"] / 2000)), 3)
        opps.append(
            {
                "opportunity_id": f"opp_{i:02d}_{theme['theme_id']}",
                "opportunity_statement": statement,
                "why_it_exists": why,
                "evidence": evidence,
                "affected_user_segment": affected,
                "business_metric_affected": BUSINESS_METRIC,
                "estimated_impact": _impact_label(theme["frequency"], theme["severity"], willing),
                "confidence_score": conf,
                "research_questions": [
                    "What must be true for this segment to attempt a first purchase in a new category?",
                    "Is the barrier awareness, trust, economics, assortment, or habit — or a sequence of these?",
                    "How large is the addressable MAC subset facing this barrier weekly?",
                ],
                "root_cause": root,
                "business_value": (
                    "Improving understanding here is prerequisite to raising new-category purchase rate "
                    "among monthly active customers."
                ),
            }
        )

    # Cross-cutting opportunity from willing segments
    if willing:
        opps.append(
            {
                "opportunity_id": "opp_cross_willing_segments",
                "opportunity_statement": (
                    "Opportunity to prioritize research on segments already showing conditional "
                    f"willingness to experiment ({', '.join(willing[:4])})."
                ),
                "why_it_exists": (
                    "Segment inference shows uneven willingness — some cohorts state conditions under "
                    "which they would try new categories."
                ),
                "evidence": [
                    {
                        "review_id": s.get("evidence_reviews", [{}])[0].get("review_id"),
                        "source": s.get("evidence_reviews", [{}])[0].get("source"),
                        "text": s.get("evidence_reviews", [{}])[0].get("text"),
                        "rating": s.get("evidence_reviews", [{}])[0].get("rating"),
                    }
                    for s in segments
                    if s.get("willingness_to_experiment") in {"High", "Medium"} and s.get("evidence_reviews")
                ][:5],
                "affected_user_segment": willing,
                "business_metric_affected": BUSINESS_METRIC,
                "estimated_impact": "High — focusing interviews where latent demand exists improves learning velocity",
                "confidence_score": 0.78,
                "research_questions": [
                    "Which trigger (life event, stock-out elsewhere, discount, recommendation) converts willingness into trial?",
                    "Do willing segments differ in the information they need pre-trial?",
                ],
                "root_cause": "Willingness is conditional and unevenly distributed across segments.",
                "business_value": (
                    "Raises research efficiency for Growth by focusing on segments most likely to "
                    "move the new-category MAC metric."
                ),
            }
        )

    opps.sort(key=lambda o: o["confidence_score"], reverse=True)
    return opps


def run_opportunities(
    themes_path: Path | None = None,
    segments_path: Path | None = None,
    reviews_path: Path | None = None,
    output_path: Path | None = None,
) -> list[dict[str, Any]]:
    themes = json.loads((themes_path or THEMES_PATH).read_text(encoding="utf-8"))
    segments = json.loads((segments_path or SEGMENTS_PATH).read_text(encoding="utf-8"))
    reviews = json.loads((reviews_path or ANALYZED_PATH).read_text(encoding="utf-8"))
    opps = opportunities_from_artifacts(themes, segments, reviews)
    out = output_path or OPPORTUNITIES_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(opps, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[opportunities] Generated {len(opps)} opportunity cards -> {out}")
    return opps
