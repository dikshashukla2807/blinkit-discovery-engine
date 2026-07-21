from fastapi import APIRouter, Query

from app.services.data_loader import filter_reviews, load_all

router = APIRouter(prefix="/api/evidence", tags=["evidence"])


@router.get("")
def explore_evidence(
    source: str | None = None,
    rating_min: float | None = None,
    rating_max: float | None = None,
    theme: str | None = None,
    segment: str | None = None,
    sentiment: str | None = None,
    q: str | None = Query(None, description="Full-text search"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    reviews = load_all()["reviews"]
    filtered = filter_reviews(
        reviews,
        source=source,
        rating_min=rating_min,
        rating_max=rating_max,
        theme=theme,
        segment=segment,
        sentiment=sentiment,
        q=q,
    )
    page = filtered[offset : offset + limit]
    # Trim heavy fields for list view
    items = [
        {
            "review_id": r.get("review_id"),
            "source": r.get("source"),
            "username": r.get("username"),
            "rating": r.get("rating"),
            "review_date": r.get("review_date"),
            "text": r.get("cleaned_text"),
            "original_text": r.get("original_text"),
            "language": r.get("language"),
            "was_translated": r.get("was_translated"),
            "sentiment": r.get("sentiment"),
            "emotion": r.get("emotion"),
            "urgency": r.get("urgency"),
            "shopping_intent": r.get("shopping_intent"),
            "mentioned_categories": r.get("mentioned_categories"),
            "inferred_segments": r.get("inferred_segments"),
            "theme_id": r.get("theme_id"),
            "url": r.get("url"),
            "habit_phrases": r.get("habit_phrases"),
            "discovery_mentions": r.get("discovery_mentions"),
            "trust_mentions": r.get("trust_mentions"),
            "price_mentions": r.get("price_mentions"),
            "search_mentions": r.get("search_mentions"),
            "recommendation_mentions": r.get("recommendation_mentions"),
        }
        for r in page
    ]
    return {"total": len(filtered), "offset": offset, "limit": limit, "items": items}


@router.get("/filters")
def filter_options():
    data = load_all()
    reviews = data["reviews"]
    sources = sorted({r.get("source") for r in reviews if r.get("source")})
    sentiments = sorted({r.get("sentiment") for r in reviews if r.get("sentiment")})
    themes = [{"id": t["theme_id"], "title": t["title"]} for t in data["themes"]]
    segments = [s["name"] for s in data["segments"]]
    return {
        "sources": sources,
        "sentiments": sentiments,
        "themes": themes,
        "segments": segments,
    }
