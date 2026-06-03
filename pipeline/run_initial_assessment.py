"""Stage 1 runner: initial assessment."""
import json
from pathlib import Path

from adaptive.difficulty_mapper import DifficultyMapper
from adaptive.learner_state_manager import LearnerStateManager
from llm.qwen_client import QwenClient
from llm.quiz_evaluator import QuizEvaluator
from llm.quiz_generator import QuizGenerator

from config.settings import TOPIC, INITIAL_QUIZ_QUESTION_COUNT

# TOPIC = "ALL of Linear Algebra in 7 minutes"
TOPIC = "Linear Algebra"

QUIZ_OUT = "data/intermediate/quizzes/initial_quiz.json"
SUBMISSION_OUT = "data/intermediate/quizzes/quiz_submission.json"
SCORE_OUT = "data/intermediate/quizzes/quiz_score.json"
LEARNER_STATE_OUT = "data/intermediate/learner_state/learner_state.json"


def save_json(data, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def collect_answers(quiz: dict) -> dict:
    answers = {}

    print("\n=== Initial Quiz ===")
    for q in quiz["questions"]:
        print(f"\n{q['question_id']}: {q['question']}")
        for label, option in q["options"].items():
            print(f"  {label}. {option}")

        ans = input("Your answer (A/B/C/D): ").strip().upper()
        while ans not in {"A", "B", "C", "D"}:
            ans = input("Please enter A, B, C, or D: ").strip().upper()

        answers[q["question_id"]] = ans

    return {"quiz_id": quiz["quiz_id"], "answers": answers}


def main() -> None:
    client = QwenClient()
    generator = QuizGenerator(client)
    evaluator = QuizEvaluator()

    quiz = generator.generate_quiz(
    topic=TOPIC,
    num_questions=INITIAL_QUIZ_QUESTION_COUNT,
    )
    save_json(quiz, QUIZ_OUT)

    submission = collect_answers(quiz)
    save_json(submission, SUBMISSION_OUT)

    score = evaluator.evaluate(quiz, submission)
    difficulty = DifficultyMapper.score_to_difficulty(score["normalized_score_0_to_10"])
    score["difficulty"] = difficulty
    save_json(score, SCORE_OUT)

    learner_state = LearnerStateManager.build_initial_state(
        topic=TOPIC,
        quiz_id=quiz["quiz_id"],
        initial_score=score["normalized_score_0_to_10"],
        difficulty=difficulty,
    )
    LearnerStateManager.save(learner_state, LEARNER_STATE_OUT)

    print("\n=== Result ===")
    print(json.dumps(score, indent=2))
    print("\nLearner state saved to:", LEARNER_STATE_OUT)


if __name__ == "__main__":
    main()