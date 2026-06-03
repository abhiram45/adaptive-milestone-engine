import json
from pathlib import Path

from llm.qwen_client import QwenClient
from llm.semantic_cycle_detector import SemanticCycleDetector

LEARNING_PATH_PATH = "data/intermediate/learning_paths/learning_path.json"
OUTPUT_JSON_PATH = "data/intermediate/learning_paths/semantic_cycle_eval.json"
OUTPUT_TEXT_PATH = "data/intermediate/learning_paths/semantic_cycle_eval_reasoning.txt"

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
    
    nodes = learning_path.get("nodes", [])
    if not nodes:
        print("Error: No nodes found in learning path.")
        return
        
    print(f"Loaded {len(nodes)} nodes. Running Semantic Cycle Detection...")
    client = QwenClient()
    detector = SemanticCycleDetector(client)
    
    result = detector.detect_cycles(nodes)
    
    eval_json = result["json"]
    reasoning = result["reasoning"]
    
    save_json(eval_json, OUTPUT_JSON_PATH)
    
    with open(OUTPUT_TEXT_PATH, "w", encoding="utf-8") as f:
        f.write(reasoning)
        
    print(f"\nEvaluation JSON saved to: {OUTPUT_JSON_PATH}")
    print(f"Reasoning log saved to: {OUTPUT_TEXT_PATH}")
    
    if eval_json.get("has_semantic_cycle", False):
        print("\n⚠️ WARNING: Semantic Cycles Detected!")
        for cycle in eval_json.get("cycles", []):
            print(f"  Cycle between: {cycle}")
    else:
        print("\n✅ SUCCESS: No semantic cycles detected. The graph is pedagogically sound.")

if __name__ == "__main__":
    main()
