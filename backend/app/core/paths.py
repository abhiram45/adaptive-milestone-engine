from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_DIR = PROJECT_ROOT / "data"
INTERMEDIATE_DIR = DATA_DIR / "intermediate"

LEARNER_STATE_PATH = INTERMEDIATE_DIR / "learner_state" / "learner_state.json"
INITIAL_QUIZ_PATH = INTERMEDIATE_DIR / "quizzes" / "initial_quiz.json"
INITIAL_QUIZ_SUBMISSION_PATH = INTERMEDIATE_DIR / "quizzes" / "quiz_submission.json"
INITIAL_QUIZ_SCORE_PATH = INTERMEDIATE_DIR / "quizzes" / "quiz_score.json"
LEARNING_PATH_PATH = INTERMEDIATE_DIR / "learning_paths" / "learning_path.json"

GENERATED_COURSE_MANIFEST_PATH = INTERMEDIATE_DIR.parent / "output" / "generated_course" / "generated_course_manifest.json"
YOUTUBE_COURSE_MANIFEST_PATH = INTERMEDIATE_DIR.parent / "output" / "youtube_course" / "youtube_course_manifest.json"

POST_QUIZ_PATH = INTERMEDIATE_DIR / "quizzes" / "post_quiz.json"
POST_QUIZ_SUBMISSION_PATH = INTERMEDIATE_DIR / "quizzes" / "post_quiz_submission.json"
POST_QUIZ_SCORE_PATH = INTERMEDIATE_DIR / "quizzes" / "post_quiz_score.json"
ADAPTIVE_UPDATE_PATH = INTERMEDIATE_DIR / "learner_state" / "adaptive_update.json"
LEARNER_PROFILE_PATH = DATA_DIR / "profile" / "learner_profile.json"