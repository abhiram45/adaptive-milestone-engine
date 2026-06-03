from typing import Any, Dict, List
from llm.qwen_client import QwenClient

class SemanticCycleDetector:
    def __init__(self, client: QwenClient):
        self.client = client

    def _build_prompt(self, nodes: List[Dict[str, str]]) -> List[Dict[str, str]]:
        system = (
            "You are an expert pedagogical auditor. "
            "Return ONLY valid JSON. "
            "You must analyze a curriculum graph for semantic circular dependencies."
        )

        nodes_str = ""
        for node in nodes:
            nodes_str += f"- [{node['id']}] {node['title']}: {node.get('one_line_goal', '')}\n"

        user = f"""
I have generated a list of nodes for a learning path. 
I need you to perform a Global Context Analysis to detect any "Semantic Cycles" (Catch-22s).

A Semantic Cycle exists when Topic A inherently requires prior knowledge of Topic B to be understood, BUT Topic B also inherently requires prior knowledge of Topic A. This makes it impossible for a beginner to learn either one first.

Here are the nodes in the curriculum:
{nodes_str}

Analyze the semantic meaning of these educational topics.
Are there any two or more nodes that form a semantic cycle? 

Return ONLY JSON in this exact structure:
{{
  "has_semantic_cycle": boolean,
  "cycles": [
    ["ID1", "ID2"] // IDs of the nodes caught in a Catch-22. Empty list if none.
  ],
  "reasoning": "string explaining why these topics mutually depend on each other, or why the graph is semantically sound."
}}
"""
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

    def detect_cycles(self, nodes: List[Dict[str, str]]) -> Dict[str, Any]:
        prompt = self._build_prompt(nodes)
        
        # Use low temperature for analytical grading
        result = self.client.chat_debug(prompt, temperature=0.1)
        
        return {
            "json": result["json"],
            "reasoning": result["reasoning"],
            "raw_text": result["raw_text"]
        }
