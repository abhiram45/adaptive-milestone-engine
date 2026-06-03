"""Runtime settings and environment loading."""

from dataclasses import dataclass
import os

TOPIC = "ALL of Linear Algebra in 7 minutes"
INITIAL_QUIZ_QUESTION_COUNT = 5
MIN_DIFFICULTY = 0
MAX_DIFFICULTY = 10
LEARNING_PATH_MAX_RETRIES = 2
LEARNING_PATH_MAX_TOKENS = 4000
NODE_MAX_RETRIES = 2
NODE_MAX_TOKENS = 5000
AVAILABLE_BRANCHES = ["generated", "youtube"]
DEFAULT_SELECTED_BRANCH = None

NODES_DIR = "data/intermediate/nodes"
SLIDES_DIR = "data/intermediate/slides"
NARRATION_DIR = "data/intermediate/narration"
AUDIO_DIR = "data/intermediate/audio"
SUBTITLES_DIR = "data/intermediate/subtitles"
GENERATED_COURSE_MANIFEST_PATH = "data/output/generated_course/generated_course_manifest.json"

AMY_MODEL_PATH = "models/tts/en_US-amy-medium.onnx"
# AMY_MODEL_CONFIG_PATH = "models/tts/en_US-amy-medium.onnx.json"
AUDIO_SAMPLE_RATE = 22050

# Set YOUTUBE_API_KEY in .env only — never commit real keys
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
YOUTUBE_MAX_CANDIDATES = 5

YOUTUBE_CANDIDATES_DIR = "data/intermediate/youtube_candidates"
SELECTED_VIDEOS_DIR = "data/intermediate/selected_videos"
TRANSCRIPTS_DIR = "data/intermediate/transcripts"
CHUNK_RANGES_DIR = "data/intermediate/chunk_ranges"
CHUNKS_DIR = "data/intermediate/chunks"
YOUTUBE_COURSE_MANIFEST_PATH = "data/output/youtube_course/youtube_course_manifest.json"

TOPIC_RANGE_MIN_TOPICS = 6
TOPIC_RANGE_MAX_TOPICS = 15
TOPIC_RANGE_MAX_RETRIES = 2
# TOPIC_RANGE_MAX_TOKENS = 3000
TOPIC_RANGE_MAX_TOKENS = 2000

POST_QUIZ_QUESTION_COUNT = 5
POST_ASSESSMENT_THRESHOLD = 6

POST_QUIZ_PATH = "data/intermediate/quizzes/post_quiz.json"
POST_QUIZ_SUBMISSION_PATH = "data/intermediate/quizzes/post_quiz_submission.json"
POST_QUIZ_SCORE_PATH = "data/intermediate/quizzes/post_quiz_score.json"
ADAPTIVE_UPDATE_PATH = "data/intermediate/learner_state/adaptive_update.json"


@dataclass
class Settings:
    qwen_base_url: str = os.getenv("QWEN_BASE_URL", "http://localhost:30000/v1")
    qwen_model_name: str = os.getenv("QWEN_MODEL_NAME", "Qwen3-4B")
    youtube_api_key: str = os.getenv("YOUTUBE_API_KEY", "")
    amy_model_path: str = os.getenv("AMY_MODEL_PATH", "models/tts/en_US-amy-medium.onnx")
    # amy_config_path: str = os.getenv("AMY_CONFIG_PATH", "models/en_US-amy-medium.json")
    default_topic_count_min: int = int(os.getenv("DEFAULT_TOPIC_COUNT_MIN", "6"))
    default_topic_count_max: int = int(os.getenv("DEFAULT_TOPIC_COUNT_MAX", "15"))
    difficulty_min: int = 0
    difficulty_max: int = 10


