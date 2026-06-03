import json
from adaptive.learner_profile_manager import LearnerProfileManager
from backend.app.core.paths import LEARNING_PATH_PATH
from graph.graph_validator import GraphValidator, GraphValidationError
from graph.graph_repair import GraphRepair
from llm.learning_path_generator import LearningPathGenerator
from llm.qwen_client import QwenClient
from config.settings import LEARNING_PATH_MAX_RETRIES

def generate_and_get_learning_path() -> dict:
    profile = LearnerProfileManager.load()

    topic = profile["topic"]
    current_level = profile["current_level"]
    target_level = profile.get("target_milestone")
    
    if target_level is None:
        # Fallback to +1 level if target milestone wasn't set explicitly
        target_level = min(10, current_level + 1)
        profile["target_milestone"] = target_level
        LearnerProfileManager.save(profile)

    client = QwenClient()
    generator = LearningPathGenerator(client)
    repairer = GraphRepair(client)

    # Initial generation
    learning_path = generator.generate_learning_path(
        topic=topic,
        current_level=current_level,
        target_level=target_level,
        strengths=profile.get("strengths", []),
        weaknesses=profile.get("weaknesses", []),
        improvement_areas=profile.get("improvement_areas", []),
    )

    # Retry loop for graph validation before proceeding to any downstream steps
    for attempt in range(LEARNING_PATH_MAX_RETRIES + 1):
        try:
            GraphValidator.validate_learning_path(learning_path)
            # Valid graph – save and return
            LEARNING_PATH_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(LEARNING_PATH_PATH, "w", encoding="utf-8") as f:
                json.dump(learning_path, f, indent=2, ensure_ascii=False)
            return learning_path
        except GraphValidationError as e:
            print(f"Graph validation failed on attempt {attempt + 1}: {e}", flush=True)
            if attempt == LEARNING_PATH_MAX_RETRIES:
                raise
            
            # Repair the broken learning path for the next attempt
            learning_path = repairer.repair_learning_path(
                topic=topic,
                current_level=current_level,
                target_level=target_level,
                broken_json=learning_path,
                error_message=str(e),
            )
    raise RuntimeError("Failed to generate a valid learning path after retries")


def get_existing_learning_path() -> dict:
    with open(LEARNING_PATH_PATH, "r", encoding="utf-8") as f:
        return json.load(f)