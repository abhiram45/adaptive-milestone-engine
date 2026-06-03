import re
from typing import Any, Dict, List

from llm.qwen_client import QwenClient


class QuizGenerator:
    def __init__(self, client: QwenClient) -> None:
        self.client = client

    @staticmethod
    def _slugify(text: str) -> str:
        text = text.lower().strip()
        text = re.sub(r"[^a-z0-9]+", "_", text)
        return text.strip("_")

    def build_prompt(self, topic: str, num_questions: int = 5) -> List[Dict[str, str]]:
        system = (
            "You are an expert educational quiz generator. "
            "Return only valid JSON. "
            "Generate an MCQ quiz that estimates learner familiarity with the topic. "
            "Each question must have exactly 4 options: A, B, C, D. "
            "Include correct_answer and explanation."
        )

        user = f"""
Generate an initial diagnostic quiz for the topic: "{topic}"

Requirements:
- Number of questions: {num_questions}
- Difficulty spread: easy to medium
- Output only JSON
- Use this exact structure:

{{
  "quiz_id": "string",
  "topic": "string",
  "questions": [
    {{
      "question_id": "q1",
      "type": "mcq",
      "question": "string",
      "options": {{
        "A": "string",
        "B": "string",
        "C": "string",
        "D": "string"
      }},
      "correct_answer": "A|B|C|D",
      "explanation": "string"
    }}
  ]
}}
"""
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

    def build_post_quiz_prompt(
        self,
        topic: str,
        source_material: str,
        num_questions: int = 5,
    ) -> List[Dict[str, str]]:
        system = (
            "You are an expert educational quiz generator. "
            "Return only valid JSON. "
            "Generate an MCQ quiz only from the provided learning material. "
            "Do not rely on outside knowledge. "
            "Each question must have exactly 4 options: A, B, C, D. "
            "Include correct_answer and explanation."
        )

        user = f"""
Generate a post-course quiz for the topic: "{topic}"

Requirements:
- Number of questions: {num_questions}
- Use only the provided source material
- Focus on conceptual understanding and retention
- Output only JSON
- Use this exact structure:

{{
  "quiz_id": "string",
  "topic": "string",
  "questions": [
    {{
      "question_id": "q1",
      "type": "mcq",
      "question": "string",
      "options": {{
        "A": "string",
        "B": "string",
        "C": "string",
        "D": "string"
      }},
      "correct_answer": "A|B|C|D",
      "explanation": "string"
    }}
  ]
}}

Source material:
{source_material}
"""
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

    def generate_quiz(self, topic: str, num_questions: int = 5) -> Dict[str, Any]:
        data = self.client.chat_json(self.build_prompt(topic, num_questions=num_questions))

        if "quiz_id" not in data or not data["quiz_id"]:
            data["quiz_id"] = f"quiz_{self._slugify(topic)}_initial"

        if "topic" not in data or not data["topic"]:
            data["topic"] = topic

        return data

    def generate_post_quiz(
        self,
        topic: str,
        source_material: str,
        num_questions: int = 5,
    ) -> Dict[str, Any]:
        data = self.client.chat_json(
            self.build_post_quiz_prompt(
                topic=topic,
                source_material=source_material,
                num_questions=num_questions,
            )
        )

        if "quiz_id" not in data or not data["quiz_id"]:
            data["quiz_id"] = f"quiz_{self._slugify(topic)}_post"

        if "topic" not in data or not data["topic"]:
            data["topic"] = topic

        return data