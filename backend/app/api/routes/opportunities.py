from fastapi import APIRouter, HTTPException

from app.services.data_loader import load_all

router = APIRouter(prefix="/api/opportunities", tags=["opportunities"])


@router.get("")
def list_opportunities():
    return load_all()["opportunities"]


@router.get("/{opportunity_id}")
def get_opportunity(opportunity_id: str):
    for o in load_all()["opportunities"]:
        if o.get("opportunity_id") == opportunity_id:
            return o
    raise HTTPException(status_code=404, detail="Opportunity not found")
