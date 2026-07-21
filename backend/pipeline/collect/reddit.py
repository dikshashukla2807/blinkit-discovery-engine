"""Reddit discussion collector for Blinkit / quick commerce topics."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import httpx

from app.core.config import REDDIT_RAW
from pipeline.collect.schema import normalize_record

SUBREDDITS = ("india", "bangalore", "delhi", "mumbai", "IndianFood", "Frugal_Ind")
QUERIES = (
    "blinkit",
    "blinkit grocery",
    "blinkit delivery",
    "grofers",
    "quick commerce categories",
)


def _fetch_reddit_search(query: str, limit: int = 100) -> list[dict[str, Any]]:
    """Public Reddit search via JSON endpoints (no API key required)."""
    url = "https://www.reddit.com/search.json"
    headers = {"User-Agent": "blinkit-discovery-engine/1.0 (PM research tool)"}
    params = {"q": query, "limit": min(limit, 100), "sort": "new", "t": "year"}
    try:
        with httpx.Client(timeout=30.0, headers=headers) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
    except Exception as exc:  # noqa: BLE001
        print(f"[reddit] search failed for '{query}': {exc}")
        return []

    out: list[dict[str, Any]] = []
    for child in data.get("data", {}).get("children", []):
        post = child.get("data", {})
        text = " ".join(
            filter(None, [post.get("title") or "", post.get("selftext") or ""])
        ).strip()
        if not text:
            continue
        out.append(
            normalize_record(
                source="reddit",
                review_id=str(post.get("id") or ""),
                username=post.get("author"),
                rating=None,
                review_text=text,
                review_date=str(post.get("created_utc") or ""),
                url=f"https://reddit.com{post.get('permalink', '')}",
                app_version=None,
            )
        )
    return out


def collect_reddit_discussions(count: int = 1500, save: bool = True) -> list[dict[str, Any]]:
    """Collect Reddit discussions. Optional PRAW if credentials present."""
    reviews: list[dict[str, Any]] = []
    seen: set[str] = set()

    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    if client_id and client_secret:
        try:
            import praw  # type: ignore

            reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent="blinkit-discovery-engine/1.0",
            )
            per_query = max(50, count // max(len(QUERIES), 1))
            for q in QUERIES:
                for post in reddit.subreddit("all").search(q, limit=per_query, sort="new"):
                    text = f"{post.title} {post.selftext or ''}".strip()
                    rid = str(post.id)
                    if rid in seen or not text:
                        continue
                    seen.add(rid)
                    reviews.append(
                        normalize_record(
                            source="reddit",
                            review_id=rid,
                            username=str(post.author) if post.author else None,
                            rating=None,
                            review_text=text,
                            review_date=str(post.created_utc),
                            url=f"https://reddit.com{post.permalink}",
                            app_version=None,
                        )
                    )
        except Exception as exc:  # noqa: BLE001
            print(f"[reddit] PRAW collection failed: {exc}")

    if len(reviews) < count:
        for q in QUERIES:
            for item in _fetch_reddit_search(q, limit=100):
                if item["review_id"] in seen:
                    continue
                seen.add(item["review_id"])
                reviews.append(item)
                if len(reviews) >= count:
                    break
            if len(reviews) >= count:
                break

    reviews = reviews[:count]
    if save:
        REDDIT_RAW.parent.mkdir(parents=True, exist_ok=True)
        REDDIT_RAW.write_text(json.dumps(reviews, indent=2, ensure_ascii=False), encoding="utf-8")
    return reviews


def load_reddit_raw(path: Path | None = None) -> list[dict[str, Any]]:
    p = path or REDDIT_RAW
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))
