"""Generate TF-IDF embeddings and cluster reviews by PROBLEM signals."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

from app.core.config import ANALYZED_PATH, CLEANED_PATH, CLUSTER_MODEL_PATH, EMBEDDINGS_PATH
from pipeline.analyze.extractor import analyze_review

# Problem-oriented terms get a mild boost in the document used for clustering
PROBLEM_BOOST_TERMS = [
    "discover", "explore", "category", "categories", "search", "recommend",
    "trust", "price", "stock", "habit", "same", "always", "overwhelm",
    "decision", "loyalty", "subscription", "impulse", "awareness",
]


def _problem_document(rec: dict[str, Any]) -> str:
    """Build a clustering document biased toward problem language, not sentiment."""
    base = rec.get("cleaned_text") or rec.get("review_text") or ""
    extras: list[str] = []
    for flag, token in (
        (rec.get("discovery_mentions"), "problem_discovery"),
        (rec.get("recommendation_mentions"), "problem_recommendation"),
        (rec.get("search_mentions"), "problem_search"),
        (rec.get("trust_mentions"), "problem_trust"),
        (rec.get("price_mentions"), "problem_pricing"),
        (rec.get("delivery_mentions"), "problem_delivery"),
    ):
        if flag:
            extras.extend([token] * 3)
    if rec.get("habit_phrases"):
        extras.extend(["problem_habit"] * 3)
    cats = rec.get("mentioned_categories") or []
    extras.extend([f"cat_{c.replace(' ', '_')}" for c in cats])
    # repeat problem boost terms found in text
    lower = base.lower()
    for term in PROBLEM_BOOST_TERMS:
        if term in lower:
            extras.append(term)
    return f"{base} " + " ".join(extras)


def embed_and_cluster(
    reviews: list[dict[str, Any]],
    n_clusters: int = 14,
) -> tuple[list[dict[str, Any]], np.ndarray]:
    docs = [_problem_document(r) for r in reviews]
    vectorizer = TfidfVectorizer(
        max_features=8000,
        ngram_range=(1, 2),
        min_df=3,
        max_df=0.7,
        stop_words="english",
    )
    X = vectorizer.fit_transform(docs)
    # Dense-ish embedding for storage / heatmap style analyses
    n_components = min(64, max(8, X.shape[1] - 1), X.shape[0] - 1)
    svd = TruncatedSVD(n_components=n_components, random_state=42)
    embeddings = svd.fit_transform(X)

    k = min(n_clusters, max(2, len(reviews) // 80))
    model = MiniBatchKMeans(n_clusters=k, random_state=42, batch_size=512, n_init=10)
    labels = model.fit_predict(X)

    for rec, label in zip(reviews, labels):
        rec["cluster_id"] = int(label)

    CLUSTER_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"vectorizer": vectorizer, "svd": svd, "kmeans": model},
        CLUSTER_MODEL_PATH,
    )
    np.savez_compressed(EMBEDDINGS_PATH, embeddings=embeddings, labels=labels)
    return reviews, embeddings


def run_analysis(
    input_path: Path | None = None,
    output_path: Path | None = None,
    n_clusters: int = 14,
) -> list[dict[str, Any]]:
    inp = input_path or CLEANED_PATH
    out = output_path or ANALYZED_PATH
    cleaned = json.loads(inp.read_text(encoding="utf-8"))
    analyzed = [analyze_review(r) for r in cleaned]
    analyzed, _ = embed_and_cluster(analyzed, n_clusters=n_clusters)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(analyzed, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[analyze] Extracted signals + clustered {len(analyzed)} reviews -> {out}")
    return analyzed
