from fastapi import APIRouter

from backend.app.schemas.quiz import QuizResponse, SubmitQuizRequest
from backend.app.services.post_quiz_service import get_or_generate_post_quiz, submit_post_quiz

router = APIRouter(prefix="/quiz", tags=["post-quiz"])


@router.get("/post", response_model=QuizResponse)
def get_post_quiz_route():
    return get_or_generate_post_quiz()


@router.post("/post/submit")
def submit_post_quiz_route(payload: SubmitQuizRequest):
    return submit_post_quiz(payload.answers)