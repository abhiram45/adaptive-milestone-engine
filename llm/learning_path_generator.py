"""Generate the personalized milestone learning path DAG."""

from typing import Any, Dict, List
from config.settings import LEARNING_PATH_MAX_TOKENS
from llm.qwen_client import QwenClient


class LearningPathGenerator:
    def __init__(self, client: QwenClient) -> None:
        self.client = client

    def build_prompt(
        self,
        topic: str,
        current_level: int,
        target_level: int,
        strengths: List[str],
        weaknesses: List[str],
        improvement_areas: List[str],
    ) -> List[Dict[str, str]]:
        
        strengths_str = ", ".join(strengths) if strengths else "None identified yet"
        weaknesses_str = ", ".join(weaknesses) if weaknesses else "None identified yet"
        imp_str = ", ".join(improvement_areas) if improvement_areas else "None identified yet"

        system = (
            "You are an expert personalized curriculum planner. "
            "Return only valid JSON. "
            "Your task is to generate a personalized, prerequisite-aware learning path (DAG) "
            "designed specifically to take a student from their current skill level to their next milestone target."
        )

        user = f"""
Generate a personalized learning path JSON for the topic: "{topic}"

Pedagogical Context:
- Current Skill Level: {current_level} / 10
- Target Milestone Level: {target_level} / 10
- Mastering Path: The student needs a smooth conceptual path that spans the gap between level {current_level} and level {target_level}.

Diagnostic Profile of the Student:
-Mastered Strengths (DO NOT generate basic introductory nodes for these unless needed as a foundational prerequisite bridge):
  {strengths_str}
-Severe Weaknesses (You MUST generate specific nodes addressing these concept gaps):
  {weaknesses_str}
-Partial Masteries / Improvement Areas (Include these as reinforcement nodes or objectives in the goals):
  {imp_str}

Goal:
- Design a compact, highly focused learning path that bridges the gap from level {current_level} to {target_level}.
- Structure the path specifically to address the student's weaknesses and reinforcement areas.
- Maintain a clean, logical topological order.

Constraints:
- Create a prerequisite-aware DAG
- Node IDs must be like N01, N02, N03...
- Each node must have:
  - id
  - title
  - one_line_goal
  - prereqs
- edges must be derived from prereqs
- suggested_order must be a valid topological order

Return only JSON in this exact structure:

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

    def generate_learning_path(
        self,
        topic: str,
        current_level: int,
        target_level: int,
        strengths: List[str],
        weaknesses: List[str],
        improvement_areas: List[str],
    ) -> Dict[str, Any]:
        return self.client.chat_json(
            self.build_prompt(
                topic=topic,
                current_level=current_level,
                target_level=target_level,
                strengths=strengths,
                weaknesses=weaknesses,
                improvement_areas=improvement_areas,
            ),
            temperature=0.2,
            max_tokens=LEARNING_PATH_MAX_TOKENS,
        )

    def generate_learning_path_debug(
        self,
        topic: str,
        current_level: int,
        target_level: int,
        strengths: List[str],
        weaknesses: List[str],
        improvement_areas: List[str],
    ) -> Dict[str, Any]:
        return self.client.chat_debug(
            self.build_prompt(
                topic=topic,
                current_level=current_level,
                target_level=target_level,
                strengths=strengths,
                weaknesses=weaknesses,
                improvement_areas=improvement_areas,
            ),
            temperature=0.2,
            max_tokens=LEARNING_PATH_MAX_TOKENS,
        )