import json
from adaptive.learner_profile_manager import LearnerProfileManager
from backend.app.core.paths import (
    INITIAL_QUIZ_PATH,
    INITIAL_QUIZ_SCORE_PATH,
    INITIAL_QUIZ_SUBMISSION_PATH,
)
from llm.quiz_evaluator import QuizEvaluator


def get_initial_quiz() -> dict:
    with open(INITIAL_QUIZ_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def submit_initial_quiz(answers: dict) -> dict:
    with open(INITIAL_QUIZ_PATH, "r", encoding="utf-8") as f:
        quiz = json.load(f)

    submission = {
        "quiz_id": quiz["quiz_id"],
        "answers": answers,
    }

    INITIAL_QUIZ_SUBMISSION_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(INITIAL_QUIZ_SUBMISSION_PATH, "w", encoding="utf-8") as f:
        json.dump(submission, f, indent=2, ensure_ascii=False)

    score = QuizEvaluator.evaluate(quiz, submission)
    
    # Calculate 1-10 level based on score
    # Level must be between 1 and 10
    normalized_score = score["normalized_score_0_to_10"]
    current_level = max(1, int(round(normalized_score)))

    # Analyze strengths, weaknesses, and improvement areas using LLM
    topic = quiz["topic"]
    profile_analysis = QuizEvaluator.analyze_profile(topic, quiz, score)

    # Save score
    score["level"] = current_level
    score["profile_analysis"] = profile_analysis
    with open(INITIAL_QUIZ_SCORE_PATH, "w", encoding="utf-8") as f:
        json.dump(score, f, indent=2, ensure_ascii=False)

    # Build and save learner profile
    profile = LearnerProfileManager.build_initial_profile(
        topic=topic,
        current_level=current_level,
        strengths=profile_analysis["strengths"],
        weaknesses=profile_analysis["weaknesses"],
        improvement_areas=profile_analysis["improvement_areas"],
    )
    LearnerProfileManager.save(profile)

    return {
        "initial_score": normalized_score,
        "current_level": current_level,
        "strengths": profile_analysis["strengths"],
        "weaknesses": profile_analysis["weaknesses"],
        "improvement_areas": profile_analysis["improvement_areas"],
        "next_step": "milestone_selection",
    }