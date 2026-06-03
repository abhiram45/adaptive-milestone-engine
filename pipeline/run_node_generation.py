"""Stage 3 runner: generate node artifacts for all nodes."""

import json
from pathlib import Path

from config.settings import NODE_MAX_RETRIES
from llm.qwen_client import QwenClient
from node_content.node_builder import NodeBuilder
from node_content.node_repair import NodeRepair
from node_content.node_validator import NodeValidationError, NodeValidator

LEARNING_PATH_PATH = "data/intermediate/learning_paths/learning_path.json"
NODES_OUT_DIR = "data/intermediate/nodes"


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main() -> None:
    learning_path = load_json(LEARNING_PATH_PATH)
    topic = learning_path["topic"]
    overall_difficulty = learning_path.get("target_level", learning_path.get("difficulty", 5))
    all_nodes = learning_path["nodes"]

    client = QwenClient()
    builder = NodeBuilder(client)
    repairer = NodeRepair(client)

    Path(NODES_OUT_DIR).mkdir(parents=True, exist_ok=True)

    for node in all_nodes:
        print(f"\n=== Generating node {node['id']} - {node['title']} ===", flush=True)

        node_json = builder.generate_node(
            topic=topic,
            overall_difficulty=overall_difficulty,
            node=node,
            all_nodes=all_nodes,
        )

        last_error = None

        for attempt in range(NODE_MAX_RETRIES + 1):
            try:
                NodeValidator.validate_node(node_json, expected_node=node)

                out_path = f"{NODES_OUT_DIR}/{node['id']}.json"
                save_json(node_json, out_path)

                print(f"Saved valid node JSON to: {out_path}", flush=True)
                break

            except NodeValidationError as e:
                last_error = str(e)
                print(f"Validation failed for {node['id']} on attempt {attempt + 1}:", flush=True)
                print(last_error, flush=True)

                if attempt == NODE_MAX_RETRIES:
                    raise RuntimeError(
                        f"Failed to generate valid node JSON for {node['id']} "
                        f"after {NODE_MAX_RETRIES + 1} attempts. Last error: {last_error}"
                    )

                try:
                    node_json = repairer.repair_node(
                        topic=topic,
                        overall_difficulty=overall_difficulty,
                        expected_node=node,
                        broken_json=node_json,
                        error_message=last_error,
                    )
                except Exception as repair_exc:
                    print(f"Repair attempt {attempt + 1} encountered an error: {repair_exc}. Retrying on next loop iteration...", flush=True)


if __name__ == "__main__":
    main()

