"""Repair invalid graph outputs."""

from typing import Any, Dict, List

from llm.qwen_client import QwenClient


class GraphRepair:
    def __init__(self, client: QwenClient) -> None:
        self.client = client

    def build_repair_prompt(
        self,
        topic: str,
        current_level: int,
        target_level: int,
        broken_json: Dict[str, Any],
        error_message: str,
    ) -> List[Dict[str, str]]:
        system = (
            "You are an expert curriculum planner and JSON repair assistant. "
            "You will be given a broken learning path JSON and a validation error. "
            "Return only corrected valid JSON. "
            "Do not add explanations."
        )

        user = f"""
The following learning path JSON is invalid.

Topic: "{topic}"
Current Skill Level: {current_level} / 10
Target Milestone Level: {target_level} / 10

Validation error:
{error_message}

Broken JSON:
{broken_json}

Repair it so that:
- it follows the exact required structure
- all node ids are unique
- all prereqs refer to existing node ids
- edges exactly match prereqs
- suggested_order contains every node id exactly once
- suggested_order is a valid topological order
- return only valid JSON

Required structure:
{{
  "topic": "string",
  "current_level": {current_level},
  "target_level": {target_level},
  "nodes": [
    {{
      "id": "N01",
      "title": "string",
      "one_line_goal": "string",
      "prereqs": []
    }}
  ],
  "edges": [
    {{
      "from": "N01",
      "to": "N02"
    }}
  ],
  "suggested_order": ["N01", "N02"]
}}
"""
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

    def repair_learning_path(
        self,
        topic: str,
        current_level: int,
        target_level: int,
        broken_json: Dict[str, Any],
        error_message: str,
    ) -> Dict[str, Any]:
        return self.client.chat_json(
            self.build_repair_prompt(
                topic=topic,
                current_level=current_level,
                target_level=target_level,
                broken_json=broken_json,
                error_message=error_message,
            ),
            temperature=0.0,
            max_tokens=4000,
        )

    def repair_learning_path_debug(
        self,
        topic: str,
        current_level: int,
        target_level: int,
        broken_json: Dict[str, Any],
        error_message: str,
    ) -> Dict[str, Any]:
        return self.client.chat_debug(
            self.build_repair_prompt(
                topic=topic,
                current_level=current_level,
                target_level=target_level,
                broken_json=broken_json,
                error_message=error_message,
            ),
            temperature=0.0,
            max_tokens=4000,
        )

