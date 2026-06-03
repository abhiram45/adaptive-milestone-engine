from typing import Any, Dict, List
from llm.qwen_client import QwenClient

class ExternalGroundingEvaluator:
    def __init__(self, client: QwenClient):
        self.client = client

    def _build_prompt(self, topic: str, wikipedia_toc: List[str], learning_path_nodes: List[Dict[str, str]]) -> List[Dict[str, str]]:
        system = (
            "You are an expert curriculum auditor. "
            "Return ONLY valid JSON. "
            "You must objectively compare an AI-generated learning path against an authoritative Wikipedia Table of Contents."
        )

        toc_str = "\n".join([f"- {item}" for item in wikipedia_toc])
        
        nodes_str = ""
        for node in learning_path_nodes:
            nodes_str += f"- [{node['id']}] {node['title']}: {node.get('one_line_goal', '')}\n"

        user = f"""
I am generating a learning path for the topic: "{topic}".
I want to ensure it covers the globally recognized core concepts of this topic without hallucinating irrelevant sub-theories.

Here is the "Gold Standard" Table of Contents fetched from Wikipedia for this topic:
{toc_str}

Here are the nodes currently present in my generated learning path DAG:
{nodes_str}

Please perform a semantic comparison. Does my generated DAG cover the core, essential pedagogical concepts listed in the Wikipedia TOC? 
(Ignore "History", "Etymology", and highly niche advanced applications in the Wikipedia TOC if my DAG seems aimed at a standard learner).

Are there any major core topics completely missing from my DAG?
Are there any nodes in my DAG that seem completely hallucinated, irrelevant, or out-of-scope compared to the standard Wikipedia definition?

Return ONLY JSON in this exact structure:
{{
  "coverage_score_1_to_10": 0,
  "missing_core_topics": ["list of major topics from Wikipedia we missed"],
  "hallucinated_topics": ["list of topics we included that seem completely irrelevant"],
  "commentary": "string explaining your verdict"
}}
"""
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

    def evaluate(self, topic: str, wikipedia_toc: List[str], learning_path_nodes: List[Dict[str, str]]) -> Dict[str, Any]:
        prompt = self._build_prompt(topic, wikipedia_toc, learning_path_nodes)
        
        # Use low temperature for analytical grading
        result = self.client.chat_debug(prompt, temperature=0.1)
        
        return {
            "json": result["json"],
            "reasoning": result["reasoning"],
            "raw_text": result["raw_text"]
        }
