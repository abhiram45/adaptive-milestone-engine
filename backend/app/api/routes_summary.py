from fastapi import APIRouter

from backend.app.services.summary_service import get_course_summary

router = APIRouter(prefix="/course", tags=["summary"])


@router.get("/summary")
def get_summary_route():
    return get_course_summary()