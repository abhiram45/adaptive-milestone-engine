from fastapi import APIRouter

from backend.app.schemas.quiz import QuizResponse, SubmitQuizRequest, SubmitQuizResponse
from backend.app.services.quiz_service import get_initial_quiz, submit_initial_quiz

router = APIRouter(prefix="/quiz", tags=["quiz"])


@router.get("/initial", response_model=QuizResponse)
def get_initial_quiz_route():
    return get_initial_quiz()


@router.post("/initial/submit", response_model=SubmitQuizResponse)
def submit_initial_quiz_route(payload: SubmitQuizRequest):
    return submit_initial_quiz(payload.answers)