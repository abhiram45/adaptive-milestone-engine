"""Stage 2 runner: learning-path generation."""

import json
from pathlib import Path

from adaptive.learner_state_manager import LearnerStateManager
from config.settings import LEARNING_PATH_MAX_RETRIES
from graph.graph_repair import GraphRepair
from graph.graph_validator import GraphValidationError, GraphValidator
from llm.learning_path_generator import LearningPathGenerator
from llm.qwen_client import QwenClient

LEARNER_STATE_PATH = "data/intermediate/learner_state/learner_state.json"
LEARNING_PATH_OUT = "data/intermediate/learning_paths/learning_path.json"

AUDIENCE = "Students learning linear algebra for the first time"
ASSUMPTIONS = ["Basic understanding of arthemetic operations and numbers"]
# AUDIENCE = "student who is already good at linear algebra."
# ASSUMPTIONS = ["extremely strong at all concepts of linear algebra"]


def save_json(data, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main() -> None:
    learner_state = LearnerStateManager.load(LEARNER_STATE_PATH)
    topic = learner_state["topic"]
    # difficulty = learner_state["current_difficulty"]

    client = QwenClient()
    generator = LearningPathGenerator(client)
    repairer = GraphRepair(client)

    LEARNING_PATH_DEBUG_DIR = "data/intermediate/learning_paths/debug"
    Path(LEARNING_PATH_DEBUG_DIR).mkdir(parents=True, exist_ok=True)

    # learning_path = generator.generate_learning_path(
    #     topic=topic,
    #     difficulty=difficulty,
    # )
    result = generator.generate_learning_path_debug(topic=topic, audience=AUDIENCE, assumptions=ASSUMPTIONS)
    
    learning_path = result["json"]
    reasoning = result["reasoning"]
    raw_text = result["raw_text"]
    last_error = result["error"]

    for attempt in range(LEARNING_PATH_MAX_RETRIES + 1):
        reasoning_out = Path(LEARNING_PATH_DEBUG_DIR) / f"attempt_{attempt + 1}_reasoning.txt"
        with open(reasoning_out, "w", encoding="utf-8") as f:
            f.write(reasoning)
            
        if last_error:
            bad_json_out = Path(LEARNING_PATH_DEBUG_DIR) / f"attempt_{attempt + 1}_broken.txt"
            with open(bad_json_out, "w", encoding="utf-8") as f:
                f.write(raw_text)
                
            print(f"\nJSON Parse failed on attempt {attempt + 1}: {last_error}")
            
            if attempt == LEARNING_PATH_MAX_RETRIES:
                break
                
            result = repairer.repair_learning_path_debug(
                topic=topic,
                broken_json={"raw_text": raw_text},
                error_message=f"JSON Parse Error: {last_error}",
            )
            learning_path = result["json"]
            reasoning = result["reasoning"]
            raw_text = result["raw_text"]
            last_error = result["error"]
            continue

        try:
            GraphValidator.validate_learning_path(learning_path)
            save_json(learning_path, LEARNING_PATH_OUT)

            print(f"\nLearning path generated successfully on attempt {attempt + 1}.")
            print(f"Saved to: {LEARNING_PATH_OUT}")
            print(json.dumps(learning_path, indent=2))
            return

        except GraphValidationError as e:
            last_error = str(e)
            print(f"\nValidation failed on attempt {attempt + 1}:")
            print(last_error)
            
            bad_json_out = Path(LEARNING_PATH_DEBUG_DIR) / f"attempt_{attempt + 1}_broken.json"
            save_json(learning_path, str(bad_json_out))

            if attempt == LEARNING_PATH_MAX_RETRIES:
                break

            # learning_path = repairer.repair_learning_path(
            #     topic=topic,
            #     difficulty=difficulty,
            #     broken_json=learning_path,
            #     error_message=last_error,
            # )
            result = repairer.repair_learning_path_debug(
                topic=topic,
                broken_json=learning_path,
                error_message=last_error,
            )
            learning_path = result["json"]
            reasoning = result["reasoning"]
            raw_text = result["raw_text"]
            last_error = result["error"]

    raise RuntimeError(
        f"Failed to generate a valid learning path after "
        f"{LEARNING_PATH_MAX_RETRIES + 1} attempts. Last error: {last_error}"
    )


if __name__ == "__main__":
    main()
