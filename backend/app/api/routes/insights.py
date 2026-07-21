from fastapi import APIRouter, HTTPException

from app.services.data_loader import load_all

router = APIRouter(prefix="/api/insights", tags=["insights"])


@router.get("")
def list_insights():
    return load_all()["insights"]


@router.get("/questions")
def product_questions():
    return load_all()["questions"]


@router.get("/{insight_id}")
def get_insight(insight_id: str):
    for item in load_all()["insights"]:
        if item.get("insight_id") == insight_id:
            return item
    raise HTTPException(status_code=404, detail="Insight not found")
