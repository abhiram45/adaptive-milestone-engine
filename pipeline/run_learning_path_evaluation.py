"""Standalone evaluator pipeline for testing learning path pedagogical quality."""

import argparse
import json
from pathlib import Path

from llm.learning_path_evaluator import LearningPathEvaluator
from llm.qwen_client import QwenClient

DEFAULT_INPUT_PATH = "data/intermediate/learning_paths/learning_path.json"
DEFAULT_OUTPUT_JSON_PATH = "data/intermediate/learning_paths/learning_path_evaluation.json"
DEFAULT_OUTPUT_REASONING_PATH = "data/intermediate/learning_paths/learning_path_evaluation_reasoning.txt"


def save_json(data, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_text(text: str, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a generated learning path.")
    parser.add_argument("--input", type=str, default=DEFAULT_INPUT_PATH, help="Path to input learning_path.json")
    parser.add_argument("--output", type=str, default=DEFAULT_OUTPUT_JSON_PATH, help="Path to output evaluation json")
    parser.add_argument("--reasoning-output", type=str, default=DEFAULT_OUTPUT_REASONING_PATH, help="Path to output reasoning text")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file {input_path} not found.")
        return

    with open(input_path, "r", encoding="utf-8") as f:
        learning_path_content = f.read()

    print(f"Loading learning path from {input_path}...")
    
    # Init client and evaluator
    client = QwenClient()
    evaluator = LearningPathEvaluator(client)

    print("Running LLM Evaluation. This may take a moment...")
    result = evaluator.evaluate(learning_path_content)

    json_obj = result.get("json")
    reasoning = result.get("reasoning", "")
    error = result.get("error")

    if error:
        print(f"Evaluation encountered a JSON parsing error: {error}")
        print("Saving raw generation dump...")
        save_text(result.get("raw_text", ""), str(Path(args.output).with_suffix('.txt')))
        save_text(reasoning, args.reasoning_output)
        return

    if json_obj:
        save_json(json_obj, args.output)
        print(f"Evaluation JSON saved to: {args.output}")

    if reasoning:
        save_text(reasoning, args.reasoning_output)
        print(f"Reasoning log saved to: {args.reasoning_output}")

    if json_obj:
        verdict = json_obj.get("overall_semantic_verdict", "Unknown")
        print(f"\nCompleted! Overall Verdict: {verdict}")


if __name__ == "__main__":
    main()
