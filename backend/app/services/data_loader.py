"""Load processed artifacts for API responses."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.core.config import (
    ANALYZED_PATH,
    INSIGHTS_PATH,
    INTERVIEW_PATH,
    OPPORTUNITIES_PATH,
    OVERVIEW_PATH,
    QUESTIONS_PATH,
    SEGMENTS_PATH,
    THEMES_PATH,
)


def _read(path: Path) -> Any:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_all() -> dict[str, Any]:
    return {
        "overview": _read(OVERVIEW_PATH) or {},
        "themes": _read(THEMES_PATH) or [],
        "insights": _read(INSIGHTS_PATH) or [],
        "segments": _read(SEGMENTS_PATH) or [],
        "opportunities": _read(OPPORTUNITIES_PATH) or [],
        "questions": _read(QUESTIONS_PATH) or [],
        "interview": _read(INTERVIEW_PATH) or {},
        "reviews": _read(ANALYZED_PATH) or [],
    }


def reload_data() -> dict[str, Any]:
    load_all.cache_clear()
    return load_all()


def filter_reviews(
    reviews: list[dict[str, Any]],
    *,
    source: str | None = None,
    rating_min: float | None = None,
    rating_max: float | None = None,
    theme: str | None = None,
    segment: str | None = None,
    sentiment: str | None = None,
    q: str | None = None,
) -> list[dict[str, Any]]:
    out = reviews
    if source:
        out = [r for r in out if (r.get("source") or "").lower() == source.lower()]
    if sentiment:
        out = [r for r in out if (r.get("sentiment") or "").lower() == sentiment.lower()]
    if theme:
        out = [
            r
            for r in out
            if r.get("theme_id") == theme or theme.lower() in (r.get("theme_id") or "").lower()
        ]
    if segment:
        sl = segment.lower()
        out = [
            r
            for r in out
            if any(sl in (s or "").lower() for s in (r.get("inferred_segments") or []))
        ]
    if rating_min is not None:
        out = [r for r in out if r.get("rating") is not None and float(r["rating"]) >= rating_min]
    if rating_max is not None:
        out = [r for r in out if r.get("rating") is not None and float(r["rating"]) <= rating_max]
    if q:
        ql = q.lower()
        out = [
            r
            for r in out
            if ql in (r.get("cleaned_text") or "").lower()
            or ql in (r.get("original_text") or "").lower()
            or ql in (r.get("username") or "").lower()
        ]
    return out
