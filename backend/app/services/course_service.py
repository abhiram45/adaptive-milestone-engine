import json
import traceback

from adaptive.learner_profile_manager import LearnerProfileManager
from backend.app.core.paths import INITIAL_QUIZ_PATH
from llm.qwen_client import QwenClient
from llm.quiz_generator import QuizGenerator


def start_course(topic: str) -> dict:
    try:
        print(f"[course_service] start_course called with topic={topic}")

        client = QwenClient()
        print("[course_service] QwenClient initialized")

        generator = QuizGenerator(client)
        print("[course_service] QuizGenerator initialized")

        quiz = generator.generate_quiz(topic=topic, num_questions=5)
        print("[course_service] Quiz generated successfully")

        INITIAL_QUIZ_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(INITIAL_QUIZ_PATH, "w", encoding="utf-8") as f:
            json.dump(quiz, f, indent=2, ensure_ascii=False)

        print(f"[course_service] Quiz saved to {INITIAL_QUIZ_PATH}")

        return {
            "status": "ok",
            "topic": topic,
            "next_step": "initial_quiz",
            "quiz_id": quiz["quiz_id"],
        }

    except Exception as e:
        print("[course_service] ERROR:")
        traceback.print_exc()
        raise


def set_milestone(target_level: int) -> dict:
    try:
        print(f"[course_service] set_milestone called with target_level={target_level}")
        profile = LearnerProfileManager.load()
        profile = LearnerProfileManager.set_target_milestone(profile, target_level)
        LearnerProfileManager.save(profile)
        
        return {
            "status": "ok",
            "current_level": profile["current_level"],
            "target_level": target_level,
            "next_step": "learning_path",
        }
    except ValueError as e:
        # Re-raise Pydantic or FastAPI HTTPExceptions in route instead
        print(f"[course_service] Validation failed: {e}")
        raise
    except Exception as e:
        print("[course_service] ERROR in set_milestone:")
        traceback.print_exc()
        raise