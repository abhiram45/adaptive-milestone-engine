from typing import Dict, List, Optional
from pydantic import BaseModel


class QuizQuestion(BaseModel):
    question_id: str
    type: str
    question: str
    options: Dict[str, str]
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None


class QuizResponse(BaseModel):
    quiz_id: str
    topic: str
    questions: List[QuizQuestion]


class SubmitQuizRequest(BaseModel):
    answers: Dict[str, str]


class SubmitQuizResponse(BaseModel):
    initial_score: float
    current_level: int
    strengths: List[str]
    weaknesses: List[str]
    improvement_areas: List[str]
    next_step: str