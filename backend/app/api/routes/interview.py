from fastapi import APIRouter

from app.services.data_loader import load_all

router = APIRouter(prefix="/api/interview", tags=["interview"])


@router.get("")
def get_interview_plan():
    return load_all()["interview"]
