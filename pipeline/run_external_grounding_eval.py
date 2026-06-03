import json
from pathlib import Path

from llm.qwen_client import QwenClient
from llm.syllabus_fetcher import SyllabusFetcher
from llm.external_grounding_evaluator import ExternalGroundingEvaluator

LEARNING_PATH_PATH = "data/intermediate/learning_paths/learning_path.json"
OUTPUT_JSON_PATH = "data/intermediate/learning_paths/external_grounding_eval.json"
OUTPUT_TEXT_PATH = "data/intermediate/learning_paths/external_grounding_eval_reasoning.txt"

def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(data: dict, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def main():
    print(f"Loading learning path from {LEARNING_PATH_PATH}...")
    learning_path = load_json(LEARNING_PATH_PATH)
    
    topic = learning_path.get("topic", "")
    nodes = learning_path.get("nodes", [])
    
    if not topic:
        print("Error: No topic found in learning path.")
        return
        
    print(f"Fetching Wikipedia Table of Contents for '{topic}'...")
    wikipedia_toc = SyllabusFetcher.fetch_wikipedia_toc(topic)
    
    if not wikipedia_toc:
        print("Failed to fetch Wikipedia TOC. Cannot perform external grounding.")
        return
        
    print(f"Fetched {len(wikipedia_toc)} sections from Wikipedia.")
    
    print("Running LLM External Grounding Evaluation. This may take a moment...")
    client = QwenClient()
    evaluator = ExternalGroundingEvaluator(client)
    
    result = evaluator.evaluate(
        topic=topic,
        wikipedia_toc=wikipedia_toc,
        learning_path_nodes=nodes
    )
    
    eval_json = result["json"]
    reasoning = result["reasoning"]
    
    save_json(eval_json, OUTPUT_JSON_PATH)
    
    with open(OUTPUT_TEXT_PATH, "w", encoding="utf-8") as f:
        f.write(reasoning)
        
    print(f"\nEvaluation JSON saved to: {OUTPUT_JSON_PATH}")
    print(f"Reasoning log saved to: {OUTPUT_TEXT_PATH}")
    
    print("\nCompleted! External Grounding Score:", eval_json.get("coverage_score_1_to_10", 0), "/ 10")
    print(f"Missing Core Topics: {len(eval_json.get('missing_core_topics', []))}")
    print(f"Hallucinated Topics: {len(eval_json.get('hallucinated_topics', []))}")

if __name__ == "__main__":
    main()
