# Learning Path Evaluation & Validation Architecture

The adaptive course engine uses a rigorous multi-layered pipeline to ensure the generated Learning Path DAGs are mathematically sound, pedagogically effective, grounded in real-world facts, and strictly traversable by human learners.

---

## 1. Deterministic Structural Checks
**Location:** `graph/validator.py` & `graph/repair.py`

This is the primary defense layer. It runs silently during the generation phase to ensure the raw JSON structure is a mathematically valid Directed Acyclic Graph.

### Execution Steps:
1. `LearningPathGenerator` prompts the LLM for a JSON DAG.
2. The raw JSON is passed to `GraphValidator`.
3. The Validator asserts that node IDs exist, edges exactly match `prereqs`, and a topological sort is possible (no structural cycles).
4. If an exception is thrown, `GraphRepair` catches the error string and feeds it back to the LLM to patch the JSON.
5. Recursion ends when a perfect DAG is formed and saved to disk.

### Data Flow:
```mermaid
graph TD
    A["run_learning_path_generation.py"] --> B["LearningPathGenerator"]
    B --> C("LLM Generates Initial JSON")
    C --> D{"GraphValidator"}
    D -- "Passes" --> E["learning_path.json"]
    D -- "Fails (e.g. Cycle)" --> F["GraphRepair"]
    F -- "Prompts LLM with Error" --> C
```

---

## 2. Pedagogical Heuristic Evaluation
**Location:** `llm/learning_path_evaluator.py`

A qualitative, "vibes-based" audit of the overall curriculum to determine if it aligns with standard teaching heuristics and the requested target audience.

### Execution Steps:
1. `run_learning_path_evaluation.py` loads `learning_path.json`.
2. The entire JSON is dumped into a prompt alongside a strict pedagogical rubric.
3. The LLM acts as an expert curriculum designer and scores the DAG from 1 to 10 on ordering, abstraction consistency, and audience alignment.
4. The output details explicit strengths, weaknesses, and a Pass/Fail verdict.

### Data Flow:
```mermaid
graph TD
    A["learning_path.json"] --> B["LearningPathEvaluator"]
    B --> C("LLM Holistic Analysis")
    C --> D["learning_path_evaluation.json"]
    C --> E["learning_path_evaluation_reasoning.txt"]
```

---

## 3. Synthetic Student Knowledge Tracing
**Location:** `llm/synthetic_student.py`

A rigorous, state-machine simulation that prevents "Impassable Edges." It simulates a student moving through the DAG to prove that no prerequisite conceptual jumps are too massive.

### Execution Steps:
1. `run_synthetic_student_eval.py` extracts the `assumptions` and `suggested_order` from the graph.
2. It initializes a "Synthetic Student" whose `accumulated_knowledge` only contains the `assumptions`.
3. It steps through the `suggested_order` one node at a time.
4. For each node, it queries the LLM: *"Given strictly the student's prior knowledge, can they learn this exact node?"*
5. If yes, the node is appended to the student's knowledge bank. If no, it logs the missing bridge concepts as a failure.

### Data Flow:
```mermaid
sequenceDiagram
    participant S as Pipeline
    participant L as LLM Gatekeeper
    participant K as Student Knowledge State
    
    S->>K: Initialize with "Assumptions"
    
    loop Every Node in Topological Order
        S->>L: Can student learn Node X using only explicit Prereqs?
        alt Yes
            L-->>S: "is_sufficient": true
            S->>K: Add Node X to learned state
        else No
            L-->>S: "is_sufficient": false
            S->>S: Log Missing Concepts & Continue
        end
    end
```

---

## 4. External Grounding (Syllabus Matching)
**Location:** `llm/external_grounding_evaluator.py` & `llm/syllabus_fetcher.py`

Guards against LLM hallucinations by comparing the generated curriculum against the authoritative structure of the internet.

### Execution Steps:
1. `run_external_grounding_eval.py` extracts the `topic` (e.g., "Linear algebra").
2. `SyllabusFetcher` queries the Wikipedia API for that specific topic and parses out the top-level Table of Contents.
3. `ExternalGroundingEvaluator` feeds both the Wikipedia TOC and the generated DAG to the LLM.
4. The LLM performs semantic overlap detection, grading how well the DAG hits Wikipedia's core pillars while flagging hallucinatory tangent nodes.

### Data Flow:
```mermaid
graph TD
    A["learning_path.json (topic)"] --> B{"Wikipedia API"}
    B -- "Returns TOC" --> C["SyllabusFetcher"]
    A -- "DAG Nodes" --> D["ExternalGroundingEvaluator"]
    C --> D
    D --> E("LLM Semantic Comparison")
    E --> F["external_grounding_eval.json"]
```

---

## 5. Semantic Cycle Detection
**Location:** `llm/semantic_cycle_detector.py`

Prevents "Pedagogical Catch-22s." While the `GraphValidator` stops structural cycles, this detector stops nodes that mutually depend on each other's *meaning*.

### Execution Steps:
1. `run_semantic_cycle_eval.py` extracts the node titles and one-line goals.
2. The entire list of topics is fed into the LLM globally.
3. The LLM is instructed to find situations where "Topic A requires knowing Topic B, but Topic B requires knowing Topic A."
4. Any detected circular dependencies are logged so the curriculum designer can re-scope the node goals.

### Data Flow:
```mermaid
graph LR
    A["learning_path.json"] --> B["Extract All Nodes & Goals"]
    B --> C["SemanticCycleDetector"]
    C --> D("LLM Global Context Analysis")
    D -- "Finds Catch-22s" --> E["semantic_cycle_eval.json"]
```
