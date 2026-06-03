from fastapi import APIRouter, HTTPException

from backend.app.schemas.course import (
    StartCourseRequest,
    StartCourseResponse,
    SetMilestoneRequest,
    SetMilestoneResponse,
)
from backend.app.services.course_service import start_course, set_milestone

router = APIRouter(prefix="/course", tags=["course"])


@router.post("/start", response_model=StartCourseResponse)
def start_course_route(payload: StartCourseRequest):
    return start_course(payload.topic)


@router.post("/milestone", response_model=SetMilestoneResponse)
def set_milestone_route(payload: SetMilestoneRequest):
    try:
        return set_milestone(payload.target_level)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))