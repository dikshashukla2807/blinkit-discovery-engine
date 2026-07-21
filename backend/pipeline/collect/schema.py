"""Normalize heterogeneous source records into one review schema."""
from __future__ import annotations

from typing import Any, Optional
import hashlib


REQUIRED_FIELDS = (
    "source",
    "review_id",
    "username",
    "rating",
    "review_text",
    "review_date",
    "url",
    "app_version",
)


def make_review_id(source: str, text: str, username: str | None, date: str | None) -> str:
    raw = f"{source}|{username or ''}|{date or ''}|{text[:200]}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def normalize_record(
    *,
    source: str,
    review_text: str,
    review_id: Optional[str] = None,
    username: Optional[str] = None,
    rating: Optional[float] = None,
    review_date: Optional[str] = None,
    url: Optional[str] = None,
    app_version: Optional[str] = None,
) -> dict[str, Any]:
    text = (review_text or "").strip()
    rid = review_id or make_review_id(source, text, username, review_date)
    return {
        "source": source,
        "review_id": rid,
        "username": username,
        "rating": rating,
        "review_text": text,
        "review_date": review_date,
        "url": url,
        "app_version": app_version,
    }
