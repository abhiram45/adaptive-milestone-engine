import json
import os
from pathlib import Path
from adaptive.post_assessment import PostAssessmentContextBuilder
from adaptive.learner_profile_manager import LearnerProfileManager
from backend.app.core.paths import (
    GENERATED_COURSE_MANIFEST_PATH,
    POST_QUIZ_PATH,
    POST_QUIZ_SCORE_PATH,
    POST_QUIZ_SUBMISSION_PATH,
    YOUTUBE_COURSE_MANIFEST_PATH,
)
from config.settings import POST_QUIZ_QUESTION_COUNT
from llm.qwen_client import QwenClient
from llm.quiz_evaluator import QuizEvaluator
from llm.quiz_generator import QuizGenerator


def get_or_generate_post_quiz() -> dict:
    profile = LearnerProfileManager.load()

    topic = profile["topic"]
    selected_branch = profile["selected_branch"]

    if POST_QUIZ_PATH.exists():
        with open(POST_QUIZ_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    if selected_branch == "generated":
        source_material = PostAssessmentContextBuilder.build_from_generated(
            str(GENERATED_COURSE_MANIFEST_PATH)
        )
    elif selected_branch == "youtube":
        source_material = PostAssessmentContextBuilder.build_from_youtube(
            str(YOUTUBE_COURSE_MANIFEST_PATH)
        )
    else:
        raise RuntimeError(f"Invalid selected_branch: {selected_branch}")

    client = QwenClient()
    generator = QuizGenerator(client)

    quiz = generator.generate_post_quiz(
        topic=topic,
        source_material=source_material,
        num_questions=POST_QUIZ_QUESTION_COUNT,
    )

    POST_QUIZ_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(POST_QUIZ_PATH, "w", encoding="utf-8") as f:
        json.dump(quiz, f, indent=2, ensure_ascii=False)

    return quiz


def submit_post_quiz(answers: dict) -> dict:
    with open(POST_QUIZ_PATH, "r", encoding="utf-8") as f:
        quiz = json.load(f)

    profile = LearnerProfileManager.load()
    current_level = profile["current_level"]
    target_level = profile.get("target_milestone")
    if target_level is None:
        target_level = min(10, current_level + 1)

    submission = {
        "quiz_id": quiz["quiz_id"],
        "answers": answers,
    }

    with open(POST_QUIZ_SUBMISSION_PATH, "w", encoding="utf-8") as f:
        json.dump(submission, f, indent=2, ensure_ascii=False)

    score = QuizEvaluator.evaluate(quiz, submission)

    with open(POST_QUIZ_SCORE_PATH, "w", encoding="utf-8") as f:
        json.dump(score, f, indent=2, ensure_ascii=False)

    post_score = score["normalized_score_0_to_10"]

    # Calculate new skill level based on quiz score
    if post_score >= 8.0:
        new_evaluated_level = target_level
        report = (
            f"Spectacular job! You scored {post_score}/10 on the assessment, "
            f"fully demonstrating mastery of the concepts required for Level {target_level}. "
            "You are now ready to tackle your next milestone!"
        )
    elif post_score >= 5.0:
        new_evaluated_level = max(1, target_level - 1)
        report = (
            f"Solid effort! You scored {post_score}/10. You've grasped most concepts but "
            f"may need to reinforce some areas to fully solidify Level {target_level}. "
            f"We suggest setting your next milestone to reinforce Level {new_evaluated_level} or {target_level}."
        )
    else:
        new_evaluated_level = max(1, current_level - 1)
        report = (
            f"You scored {post_score}/10. Some concepts proved challenging. "
            f"To build a strong foundation, we recommend stepping back to Level {new_evaluated_level} "
            "to reinforce these core concepts before moving up."
        )

    # Save to profile history
    updated_profile = LearnerProfileManager.add_milestone_result(
        profile=profile,
        post_score=post_score,
        new_evaluated_level=new_evaluated_level,
    )
    
    # Store the report in the profile's latest milestone entry for UI history
    if updated_profile.get("milestone_history"):
        updated_profile["milestone_history"][-1]["report"] = report
        
    LearnerProfileManager.save(updated_profile)

    # Clear intermediate quiz files so next milestone starts fresh
    for path in [POST_QUIZ_PATH, POST_QUIZ_SUBMISSION_PATH, POST_QUIZ_SCORE_PATH]:
        if path.exists():
            os.remove(path)

    return {
        "post_score": post_score,
        "old_level": current_level,
        "new_level": new_evaluated_level,
        "learning_report": report,
        "next_step": "milestone_selection",
    }