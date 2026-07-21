"""Apple App Store review collector for Blinkit."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.config import APPSTORE_APP_ID, APPSTORE_COUNTRY, APPSTORE_RAW
from pipeline.collect.schema import normalize_record


def collect_appstore_reviews(count: int = 1000, save: bool = True) -> list[dict[str, Any]]:
    """Collect public App Store reviews via RSS pages / scraper."""
    reviews: list[dict[str, Any]] = []
    try:
        from app_store_scraper import AppStore

        app = AppStore(country=APPSTORE_COUNTRY, app_name="blinkit", app_id=APPSTORE_APP_ID)
        app.review(how_many=count)
        for item in app.reviews:
            reviews.append(
                normalize_record(
                    source="appstore",
                    review_id=str(item.get("id") or item.get("userName") or ""),
                    username=item.get("userName"),
                    rating=float(item.get("rating") or 0),
                    review_text=item.get("review") or "",
                    review_date=str(item.get("date") or ""),
                    url=f"https://apps.apple.com/{APPSTORE_COUNTRY}/app/id{APPSTORE_APP_ID}",
                    app_version=None,
                )
            )
    except Exception as exc:  # noqa: BLE001
        print(f"[appstore] Collection skipped/failed: {exc}")

    if save:
        APPSTORE_RAW.parent.mkdir(parents=True, exist_ok=True)
        APPSTORE_RAW.write_text(json.dumps(reviews, indent=2, ensure_ascii=False), encoding="utf-8")
    return reviews


def load_appstore_raw(path: Path | None = None) -> list[dict[str, Any]]:
    p = path or APPSTORE_RAW
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))
