"""Google Play Store review collector for Blinkit."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.config import PLAYSTORE_APP_ID, PLAYSTORE_RAW
from pipeline.collect.schema import normalize_record


def collect_playstore_reviews(count: int = 1500, save: bool = True) -> list[dict[str, Any]]:
    """Collect public Play Store reviews. Falls back to empty list if scraper unavailable."""
    reviews: list[dict[str, Any]] = []
    try:
        from google_play_scraper import Sort, reviews as gp_reviews

        result, _ = gp_reviews(
            PLAYSTORE_APP_ID,
            lang="en",
            country="in",
            sort=Sort.NEWEST,
            count=count,
        )
        for item in result:
            reviews.append(
                normalize_record(
                    source="playstore",
                    review_id=str(item.get("reviewId") or ""),
                    username=item.get("userName"),
                    rating=float(item.get("score") or 0),
                    review_text=item.get("content") or "",
                    review_date=str(item.get("at") or ""),
                    url=f"https://play.google.com/store/apps/details?id={PLAYSTORE_APP_ID}",
                    app_version=item.get("reviewCreatedVersion"),
                )
            )
    except Exception as exc:  # noqa: BLE001
        print(f"[playstore] Collection skipped/failed: {exc}")

    if save:
        PLAYSTORE_RAW.parent.mkdir(parents=True, exist_ok=True)
        PLAYSTORE_RAW.write_text(json.dumps(reviews, indent=2, ensure_ascii=False), encoding="utf-8")
    return reviews


def load_playstore_raw(path: Path | None = None) -> list[dict[str, Any]]:
    p = path or PLAYSTORE_RAW
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))
