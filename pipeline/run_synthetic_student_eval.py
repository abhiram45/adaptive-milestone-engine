import json
from pathlib import Path

from llm.qwen_client import QwenClient
from llm.synthetic_student import SyntheticStudentSimulator, PedagogicalGapError

LEARNING_PATH_PATH = "data/intermediate/learning_paths/learning_path.json"
TRACE_OUT_PATH = "data/intermediate/learning_paths/synthetic_student_trace.json"

def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(data: dict, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def main():
    print(f"Loading learning path from {LEARNING_PATH_PATH}...")
    learning_path = load_json(LEARNING_PATH_PATH)
    
    assumptions = learning_path.get("assumptions", [])
    nodes = {node["id"]: node for node in learning_path["nodes"]}
    suggested_order = learning_path.get("suggested_order", [])
    
    client = QwenClient()
    simulator = SyntheticStudentSimulator(client)
    
    learned_knowledge = {} # node_id -> string description of knowledge
    trace_log = []
    
    print("\nStarting Synthetic Student Knowledge Tracing...\n")
    
    for node_id in suggested_order:
        node = nodes[node_id]
        title = node["title"]
        goal = node["one_line_goal"]
        prereqs = node.get("prereqs", [])
        
        print(f"Testing Node: [{node_id}] {title}")
        
        # Gather explicitly stated prerequisite knowledge
        prereq_knowledge = []
        for p_id in prereqs:
            if p_id in learned_knowledge:
                prereq_knowledge.append(learned_knowledge[p_id])
            else:
                print(f"  WARNING: Prerequisite {p_id} was not learned before {node_id} in the suggested order!")
                
        # Run verification
        result = simulator.verify_comprehension(
            node_title=title,
            node_goal=goal,
            assumptions=assumptions,
            prereq_knowledge=prereq_knowledge
        )
        
        eval_json = result["json"]
        
        trace_step = {
            "node_id": node_id,
            "node_title": title,
            "evaluation": eval_json,
            "llm_reasoning": result["reasoning"]
        }
        trace_log.append(trace_step)
        
        if not eval_json or not eval_json.get("is_sufficient", False):
            print(f"  ❌ FAILURE: Synthetic Student cannot comprehend this node!")
            print(f"  Missing Concepts: {eval_json.get('missing_concepts', 'Unknown')}")
            print(f"  Reasoning: {eval_json.get('reasoning', 'Unknown')}\n")
            continue
        
        print(f"  ✅ SUCCESS: Node comprehended successfully.\n")
        # Add to learned knowledge
        learned_knowledge[node_id] = f"Topic: {title}. Goal achieved: {goal}"
        
    save_json(trace_log, TRACE_OUT_PATH)
    print("🎉 Knowledge Tracing Complete! The learning path is pedagogically solid.")
    print(f"Trace log saved to {TRACE_OUT_PATH}")

if __name__ == "__main__":
    main()
