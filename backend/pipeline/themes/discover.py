"""Dynamically discover themes from problem clusters (not hardcoded labels)."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer

from app.core.config import ANALYZED_PATH, THEMES_PATH

STOP = {
    "the", "and", "for", "that", "this", "with", "from", "have", "was", "are",
    "but", "not", "you", "your", "app", "blinkit", "they", "them", "when",
    "just", "only", "into", "about", "been", "were", "will", "than", "also",
    # seed-context / boilerplate tokens that should not dominate theme titles
    "observation", "context", "buying", "often", "noticed", "came", "realized",
    "seen", "clear", "bangalore", "delhi", "mumbai", "pune", "hyderabad",
    "chennai", "noida", "gurgaon", "weekday", "weekend", "friends", "orders",
    "staples", "offline", "stores", "rush", "shops", "talking", "comparing",
    "recent", "more", "obvious",
}


def _top_terms(docs: list[str], top_n: int = 8) -> list[str]:
    if not docs:
        return []
    try:
        vec = TfidfVectorizer(max_features=2000, ngram_range=(1, 2), stop_words="english", min_df=2)
        X = vec.fit_transform(docs)
        scores = np_asarray_mean(X)
        terms = vec.get_feature_names_out()
        idx = scores.argsort()[::-1][:top_n]
        return [terms[i] for i in idx if terms[i] not in STOP]
    except Exception:  # noqa: BLE001
        bag: Counter[str] = Counter()
        for d in docs:
            for tok in re.findall(r"[a-z]{3,}", d.lower()):
                if tok not in STOP:
                    bag[tok] += 1
        return [t for t, _ in bag.most_common(top_n)]


def np_asarray_mean(X):  # type: ignore[no-untyped-def]
    import numpy as np

    return np.asarray(X.mean(axis=0)).ravel()


def _title_from_terms(terms: list[str], signal_counts: Counter[str]) -> str:
    """AI-style dynamic theme naming from cluster terms + dominant signals."""
    if signal_counts:
        dominant = signal_counts.most_common(1)[0][0]
    else:
        dominant = "user_friction"
    term_hint = ", ".join(terms[:3]) if terms else "unspecified friction"
    mapping_prefix = {
        "discovery": "Product discovery friction",
        "recommendation": "Recommendation relevance gaps",
        "search": "Search-led discovery limits",
        "trust": "Trust barriers in new categories",
        "pricing": "Price sensitivity blocking exploration",
        "delivery": "Delivery & fulfillment friction",
        "habit": "Habit-locked category repeat behaviour",
        "stock": "Assortment / availability gaps",
        "choice": "Choice overload & decision fatigue",
        "loyalty": "Loyalty concentrated in core categories",
    }
    for key, title in mapping_prefix.items():
        if key in dominant or any(key in t for t in terms[:5]):
            return f"{title}: {term_hint}"
    # fully dynamic fallback
    head = terms[0].title() if terms else dominant.replace("_", " ").title()
    return f"{head} related barrier — {term_hint}"


def _severity(reviews: list[dict[str, Any]]) -> float:
    if not reviews:
        return 0.0
    neg = sum(1 for r in reviews if r.get("sentiment") == "negative")
    high_u = sum(1 for r in reviews if r.get("urgency") == "high")
    low_rating = sum(1 for r in reviews if (r.get("rating") or 5) <= 2)
    n = len(reviews)
    return round(min(1.0, (neg / n) * 0.45 + (high_u / n) * 0.3 + (low_rating / n) * 0.4), 3)


def _confidence(reviews: list[dict[str, Any]], total: int) -> float:
    n = len(reviews)
    coverage = min(1.0, n / max(total * 0.08, 1))
    sources = len({r.get("source") for r in reviews})
    source_boost = min(0.25, sources * 0.08)
    return round(min(0.97, 0.45 + coverage * 0.35 + source_boost), 3)


def _root_causes(terms: list[str], reviews: list[dict[str, Any]]) -> list[str]:
    causes = []
    text_blob = " ".join((r.get("cleaned_text") or "")[:200] for r in reviews[:40]).lower()
    checks = [
        ("Users default to habitual reorder paths", ["always", "same", "habit", "reorder", "regular"]),
        ("Discovery surfaces do not cue adjacent categories", ["discover", "homepage", "browse", "carousel"]),
        ("Information needed for unfamiliar categories is missing", ["trust", "authenticity", "info", "expiry", "brand"]),
        ("Price / fee economics discourage small exploratory baskets", ["price", "expensive", "fee", "mrp"]),
        ("Assortment or stock inconsistency reduces willingness to retry", ["stock", "unavailable", "out of"]),
        ("Search requires prior product knowledge", ["search", "know the product"]),
        ("Recommendations reinforce existing category affinity", ["recommend", "same snacks", "suggestion"]),
        ("Cognitive load from choice overload leaves no capacity to explore", ["too many", "decision fatigue", "clutter"]),
    ]
    for label, kws in checks:
        if any(k in text_blob for k in kws) or any(any(k in t for k in kws) for t in terms):
            causes.append(label)
    return causes[:5] or ["Unclear from current evidence — needs interview validation"]


def discover_themes(reviews: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_cluster: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for r in reviews:
        cid = r.get("cluster_id")
        if cid is None:
            continue
        by_cluster[int(cid)].append(r)

    themes: list[dict[str, Any]] = []
    total = len(reviews)
    for cid, cluster_reviews in sorted(by_cluster.items(), key=lambda x: -len(x[1])):
        docs = [r.get("cleaned_text") or "" for r in cluster_reviews]
        terms = _top_terms(docs)
        signal_counts: Counter[str] = Counter()
        for r in cluster_reviews:
            if r.get("discovery_mentions"):
                signal_counts["discovery"] += 1
            if r.get("recommendation_mentions"):
                signal_counts["recommendation"] += 1
            if r.get("search_mentions"):
                signal_counts["search"] += 1
            if r.get("trust_mentions"):
                signal_counts["trust"] += 1
            if r.get("price_mentions"):
                signal_counts["pricing"] += 1
            if r.get("delivery_mentions"):
                signal_counts["delivery"] += 1
            if r.get("habit_phrases"):
                signal_counts["habit"] += 1
            blob = (r.get("cleaned_text") or "").lower()
            if "stock" in blob or "unavailable" in blob:
                signal_counts["stock"] += 1
            if "too many" in blob or "decision fatigue" in blob or "clutter" in blob:
                signal_counts["choice"] += 1
            if "loyal" in blob:
                signal_counts["loyalty"] += 1

        theme_id = f"theme_{cid:02d}"
        title = _title_from_terms(terms, signal_counts)
        reps = sorted(
            cluster_reviews,
            key=lambda r: (r.get("urgency") == "high", r.get("sentiment") == "negative"),
            reverse=True,
        )[:5]
        representative = [
            {
                "review_id": r.get("review_id"),
                "source": r.get("source"),
                "rating": r.get("rating"),
                "text": r.get("cleaned_text"),
                "url": r.get("url"),
                "segments": r.get("inferred_segments"),
            }
            for r in reps
        ]
        theme = {
            "theme_id": theme_id,
            "title": title,
            "frequency": len(cluster_reviews),
            "severity": _severity(cluster_reviews),
            "confidence": _confidence(cluster_reviews, total),
            "evidence_count": len(cluster_reviews),
            "root_causes": _root_causes(terms, cluster_reviews),
            "representative_reviews": representative,
            "problem_keywords": terms,
            "cluster_id": cid,
        }
        themes.append(theme)
        for r in cluster_reviews:
            r["theme_id"] = theme_id

    themes.sort(key=lambda t: (t["severity"] * t["frequency"]), reverse=True)
    return themes


def run_theme_discovery(
    input_path: Path | None = None,
    output_path: Path | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    inp = input_path or ANALYZED_PATH
    out = output_path or THEMES_PATH
    reviews = json.loads(inp.read_text(encoding="utf-8"))
    themes = discover_themes(reviews)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(themes, indent=2, ensure_ascii=False), encoding="utf-8")
    # persist theme_id back onto analyzed reviews
    inp.write_text(json.dumps(reviews, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[themes] Discovered {len(themes)} dynamic themes -> {out}")
    return themes, reviews
