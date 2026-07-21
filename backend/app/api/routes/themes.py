from fastapi import APIRouter, HTTPException, Query

from app.services.data_loader import load_all

router = APIRouter(prefix="/api/themes", tags=["themes"])


@router.get("")
def list_themes(segment: str | None = None, q: str | None = None):
    themes = load_all()["themes"]
    if q:
        ql = q.lower()
        themes = [t for t in themes if ql in t.get("title", "").lower()]
    if segment:
        reviews = load_all()["reviews"]
        sl = segment.lower()
        theme_ids = {
            r.get("theme_id")
            for r in reviews
            if any(sl in (s or "").lower() for s in (r.get("inferred_segments") or []))
        }
        themes = [t for t in themes if t.get("theme_id") in theme_ids]
    return themes


@router.get("/{theme_id}")
def get_theme(theme_id: str):
    for t in load_all()["themes"]:
        if t.get("theme_id") == theme_id:
            return t
    raise HTTPException(status_code=404, detail="Theme not found")
