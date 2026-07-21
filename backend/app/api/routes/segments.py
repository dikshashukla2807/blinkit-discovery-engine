from fastapi import APIRouter, HTTPException

from app.services.data_loader import load_all

router = APIRouter(prefix="/api/segments", tags=["segments"])


@router.get("")
def list_segments():
    return load_all()["segments"]


@router.get("/{segment_id}")
def get_segment(segment_id: str):
    for s in load_all()["segments"]:
        if s.get("segment_id") == segment_id:
            return s
    raise HTTPException(status_code=404, detail="Segment not found")
