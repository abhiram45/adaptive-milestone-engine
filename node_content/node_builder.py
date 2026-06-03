"""Build node-level educational artifacts."""

from typing import Any, Dict, List

from config.settings import NODE_MAX_TOKENS
from llm.qwen_client import QwenClient


class NodeBuilder:
    def __init__(self, client: QwenClient) -> None:
        self.client = client

    @staticmethod
    def _get_prereq_titles(node: Dict[str, Any], all_nodes: List[Dict[str, Any]]) -> List[str]:
        id_to_title = {n["id"]: n["title"] for n in all_nodes}
        return [id_to_title[p] for p in node.get("prereqs", []) if p in id_to_title]

    def build_prompt(
        self,
        topic: str,
        overall_difficulty: int,
        node: Dict[str, Any],
        all_nodes: List[Dict[str, Any]],
    ) -> List[Dict[str, str]]:
        prereq_titles = self._get_prereq_titles(node, all_nodes)

        system = (
            "You are an expert educational content designer. "
            "Return only valid JSON. "
            "Generate rich teaching content for a single learning node."
        )

        user = f"""
Generate a node content JSON for the following learning node.

Course topic: "{topic}"
Overall course difficulty: {overall_difficulty}

Current node:
{node}

Prerequisite titles:
{prereq_titles}

Requirements:
- Keep content aligned to the node goal and difficulty
- Make the writeup educational but concise
- Include common misconceptions
- Include worked examples
- Include a slide deck
- Include narration segments aligned to slide ids
- Return only JSON

Use this exact structure:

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

    def generate_node(
        self,
        topic: str,
        overall_difficulty: int,
        node: Dict[str, Any],
        all_nodes: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        return self.client.chat_json(
            self.build_prompt(
                topic=topic,
                overall_difficulty=overall_difficulty,
                node=node,
                all_nodes=all_nodes,
            ),
            temperature=0.2,
            max_tokens=NODE_MAX_TOKENS,
        )

