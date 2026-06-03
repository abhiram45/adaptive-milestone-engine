from typing import Any, Dict, List
from llm.qwen_client import QwenClient

class PedagogicalGapError(Exception):
    """Raised when the synthetic student encounters a missing prerequisite concept."""
    pass

class SyntheticStudentSimulator:
    def __init__(self, client: QwenClient):
        self.client = client

    def _build_prompt(self, node_title: str, node_goal: str, assumptions: List[str], prereq_knowledge: List[str]) -> List[Dict[str, str]]:
        system = (
            "You are a rigorous pedagogical evaluator acting as a synthetic student. "
            "Return ONLY valid JSON. "
            "You must determine if a student with strictly defined prior knowledge can comprehend a new topic."
        )

        assumptions_str = "\n".join([f"- {a}" for a in assumptions])
        prereqs_str = "\n".join([f"- {p}" for p in prereq_knowledge]) if prereq_knowledge else "- None (This is an entry-level node)"

        user = f"""
I am a student attempting to learn a new topic.

Here is strictly EVERYTHING I currently know (my assumptions and prior knowledge):
Assumptions:
{assumptions_str}

Knowledge from Prerequisites:
{prereqs_str}

I am about to learn the following Node:
Title: {node_title}
Goal: {node_goal}

Based ONLY on my current knowledge listed above, do I have the necessary foundational background to comprehend this new node?
Is there a missing conceptual bridge or undocumented prerequisite required to understand this node?

Return ONLY JSON in this exact structure:
{{
  "is_sufficient": boolean,
  "missing_concepts": ["list of strings", "empty if sufficient"],
  "reasoning": "string explaining why it is sufficient or what exactly is missing"
}}
"""
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

    def verify_comprehension(self, node_title: str, node_goal: str, assumptions: List[str], prereq_knowledge: List[str]) -> Dict[str, Any]:
        """
        Queries the LLM to check if the node can be comprehended given the assumptions and prereqs.
        """
        prompt = self._build_prompt(node_title, node_goal, assumptions, prereq_knowledge)
        
        # Use a low temperature for rigorous, deterministic reasoning
        result = self.client.chat_debug(prompt, temperature=0.1)
        
        return {
            "json": result["json"],
            "reasoning": result["reasoning"],
            "raw_text": result["raw_text"]
        }
