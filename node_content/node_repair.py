"""Repair invalid node artifacts."""

from typing import Any, Dict, List

from config.settings import NODE_MAX_TOKENS
from llm.qwen_client import QwenClient


class NodeRepair:
    def __init__(self, client: QwenClient) -> None:
        self.client = client

    def build_repair_prompt(
        self,
        topic: str,
        overall_difficulty: int,
        expected_node: Dict[str, Any],
        broken_json: Dict[str, Any],
        error_message: str,
    ) -> List[Dict[str, str]]:
        system = (
            "You are an expert educational JSON repair assistant. "
            "You will be given a broken node JSON and a validation error. "
            "Return only corrected valid JSON."
        )

        user = f"""
The following node JSON is invalid.

Course topic: "{topic}"
Overall difficulty: {overall_difficulty}

Expected node metadata:
{expected_node}

Validation error:
{error_message}

Broken JSON:
{broken_json}

Repair it so that:
- node_id exactly matches expected node id
- title exactly matches expected title
- one_line_goal exactly matches expected one_line_goal
- slide ids are unique
- narration segments reference valid slide ids
- every slide is covered by narration
- return only valid JSON

Required structure:

{{
  "node_id": "N01",
  "title": "string",
  "one_line_goal": "string",
  "section_writeup_md": "markdown string",
  "misconceptions": [
    {{
      "title": "string",
      "correction": "string"
    }}
  ],
  "worked_examples": [
    {{
      "title": "string",
      "problem": "string",
      "solution": "string"
    }}
  ],
  "slide_deck": {{
    "slides": [
      {{
        "slide_id": "S01",
        "title": "string",
        "bullets": ["string"],
        "speaker_notes": "string"
      }}
    ]
  }},
  "narration": {{
    "segments": [
      {{
        "segment_id": "SEG01",
        "slide_id": "S01",
        "text": "string"
      }}
    ]
  }}
}}
"""
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

    def repair_node(
        self,
        topic: str,
        overall_difficulty: int,
        expected_node: Dict[str, Any],
        broken_json: Dict[str, Any],
        error_message: str,
    ) -> Dict[str, Any]:
        return self.client.chat_json(
            self.build_repair_prompt(
                topic=topic,
                overall_difficulty=overall_difficulty,
                expected_node=expected_node,
                broken_json=broken_json,
                error_message=error_message,
            ),
            temperature=0.0,
            max_tokens=NODE_MAX_TOKENS,
        )
