from fastapi import APIRouter

from app.services.data_loader import load_all

router = APIRouter(prefix="/api/overview", tags=["overview"])


@router.get("")
def get_overview():
    return load_all()["overview"]
