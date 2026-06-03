"""Stage 6 runner: post-course reassessment."""

from typing import Any, Dict


import json
from pathlib import Path

from adaptive.learner_state_manager import LearnerStateManager
from adaptive.post_assessment import PostAssessmentContextBuilder
from adaptive.threshold_updater import ThresholdUpdater
from config.settings import (
    ADAPTIVE_UPDATE_PATH,
    GENERATED_COURSE_MANIFEST_PATH,
    POST_ASSESSMENT_THRESHOLD,
    POST_QUIZ_PATH,
    POST_QUIZ_QUESTION_COUNT,
    POST_QUIZ_SCORE_PATH,
    POST_QUIZ_SUBMISSION_PATH,
    YOUTUBE_COURSE_MANIFEST_PATH,
)
from llm.qwen_client import QwenClient
from llm.quiz_evaluator import QuizEvaluator
from llm.quiz_generator import QuizGenerator

LEARNER_STATE_PATH = "data/intermediate/learner_state/learner_state.json"


def save_json(data, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def collect_answers(quiz: dict) -> dict:
    answers = {}

    print("\n=== Post-Course Quiz ===")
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
    learner_state = LearnerStateManager.load(LEARNER_STATE_PATH)
    topic = learner_state["topic"]
    selected_branch = learner_state.get("selected_branch")

    if selected_branch == "generated":
        source_material = PostAssessmentContextBuilder.build_from_generated(
            GENERATED_COURSE_MANIFEST_PATH
        )
    elif selected_branch == "youtube":
        source_material = PostAssessmentContextBuilder.build_from_youtube(
            YOUTUBE_COURSE_MANIFEST_PATH
        )
    else:
        raise RuntimeError(
            f"selected_branch must be 'generated' or 'youtube', got: {selected_branch}"
        )

    client = QwenClient()
    generator = QuizGenerator(client)
    evaluator = QuizEvaluator()

    post_quiz = generator.generate_post_quiz(
        topic=topic,
        source_material=source_material,
        num_questions=POST_QUIZ_QUESTION_COUNT,
    )
    save_json(post_quiz, POST_QUIZ_PATH)

    submission = collect_answers(post_quiz)
    save_json(submission, POST_QUIZ_SUBMISSION_PATH)

    score = evaluator.evaluate(post_quiz, submission)
    save_json(score, POST_QUIZ_SCORE_PATH)

    adaptive_update = ThresholdUpdater.update_difficulty(
        old_difficulty=learner_state["current_difficulty"],
        post_score=score["normalized_score_0_to_10"],
        threshold=POST_ASSESSMENT_THRESHOLD,
    )
    save_json(adaptive_update, ADAPTIVE_UPDATE_PATH)

    updated_state = LearnerStateManager.apply_adaptive_update(
        state=learner_state,
        post_score=score["normalized_score_0_to_10"],
        new_difficulty=adaptive_update["new_difficulty"],
    )
    LearnerStateManager.save(updated_state, LEARNER_STATE_PATH)

    print("\n=== Post Assessment Result ===")
    print(json.dumps(score, indent=2))

    print("\n=== Adaptive Update ===")
    print(json.dumps(adaptive_update, indent=2))

    print("\nUpdated learner state saved to:")
    print(LEARNER_STATE_PATH)


if __name__ == "__main__":
    main()

