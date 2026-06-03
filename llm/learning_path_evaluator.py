"""Evaluator for learning path DAG quality."""

import json
from typing import Any, Dict

from llm.qwen_client import QwenClient


class LearningPathEvaluator:
    def __init__(self, client: QwenClient) -> None:
        self.client = client

    def evaluate(self, learning_path_json: str) -> Dict[str, Any]:
        system = (
            "You are an expert curriculum auditor and pedagogical evaluator. "
            "Your job is to deeply analyze a generated learning path (DAG) and output a JSON evaluation scheme."
        )

        user = f"""
Evaluate the following learning path in JSON.

```json
{learning_path_json}
```

Output a strictly valid JSON response based on the following evaluation criteria:

1. `ordering_score` (1-10): Evaluate if the `suggested_order` flows logically without jarring jumps or backward steps. Simpler, fundamental topics should appear before complex, derivative ones. 
2. `prerequisite_edge_score` (1-10): Assess the connections (edges/prereqs). Are the stated prerequisites actually necessary and sufficient? Are any nodes missing a vital prerequisite, or listing an unrelated one?
3. `abstraction_level_consistency` (1-10): Check if the nodes are at a similar granular level. Penalize if one node focuses on a massive topic (e.g. "All of Calculus") while another is micro-granular (e.g. "Adding 1+1").
4. `missing_bridge_concepts` (List of strings or []): Identify any logical bridging topics that are skipped. (e.g., Jumping from algebra directly to advanced physics without introducing matrices).
5. `redundancy_or_overlap_issues` (List of strings or []): Detect nodes that teach essentially the same thing, or if one node completely subsumes another.
6. `coverage_commentary` (String): Provide a qualitative review of whether the full target topic is comprehensively covered or if core conceptual pillars are missing.
7. `strengths` (List of strings): Highlight the positive aspects of the DAG (e.g., strong logic flow, good goal definitions).
8. `weaknesses` (List of strings): Highlight the main flaws in the design, pacing, or structure.
9. `goal_actionability` (1-10): Does the `one_line_goal` accurately capture the specific title's intent in an observable, actionable way?
10. `audience_alignment` (1-10): Does the complexity of the nodes align with the stated `audience` and `assumptions` fields?
11. `cognitive_load_feasibility` (1-10): Evaluate pacing. Does a node try to cram too much or too little? Does it fit a concise learning modular format?
12. `structural_bottlenecks` (String or null): Identify structural anomalies, such as a single node acting as a prerequisite for every other node, or requiring all previous nodes, which implies poor compartmentalization.
13. `overall_semantic_verdict` (String - "Pass", "Needs Revision", or "Fail"): Your final holistic pedagogical verdict.

Return ONLY this JSON format:
{{
  "ordering_score": 0,
  "prerequisite_edge_score": 0,
  "abstraction_level_consistency": 0,
  "missing_bridge_concepts": [],
  "redundancy_or_overlap_issues": [],
  "coverage_commentary": "",
  "strengths": [],
  "weaknesses": [],
  "goal_actionability": 0,
  "audience_alignment": 0,
  "cognitive_load_feasibility": 0,
  "structural_bottlenecks": null,
  "overall_semantic_verdict": ""
}}
"""
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        
        # Max tokens can be large to allow for deep reasoning / think tags in Qwen3
        return self.client.chat_debug(messages, temperature=0.0, max_tokens=4000)
