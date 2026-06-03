import json
from pathlib import Path
from typing import Any, Dict, Optional

from config.settings import DEFAULT_SELECTED_BRANCH


class LearnerStateManager:
    @staticmethod
    def build_initial_state(
        topic: str,
        quiz_id: str,
        initial_score: float,
        difficulty: int,
    ) -> Dict[str, Any]:
        return {
            "topic": topic,
            "initial_quiz_id": quiz_id,
            "initial_score": initial_score,
            "current_difficulty": difficulty,
            "selected_branch": DEFAULT_SELECTED_BRANCH,
            "completed_nodes": [],
            "branch_history": [],
        }

    @staticmethod
    def save(state: Dict[str, Any], path: str) -> None:
        out_path = Path(path)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)

    @staticmethod
    def load(path: str) -> Dict[str, Any]:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def update_selected_branch(
        state: Dict[str, Any],
        branch: str,
    ) -> Dict[str, Any]:
        state["selected_branch"] = branch

        history = state.get("branch_history", [])
        history.append(branch)
        state["branch_history"] = history

        return state

    @staticmethod
    def mark_node_completed(
        state: Dict[str, Any],
        node_id: str,
    ) -> Dict[str, Any]:
        completed = set(state.get("completed_nodes", []))
        completed.add(node_id)
        state["completed_nodes"] = sorted(completed)
        return state
    
    @staticmethod
    def apply_adaptive_update(
        state: Dict[str, Any],
        post_score: float,
        new_difficulty: int,
    ) -> Dict[str, Any]:
        state["post_score"] = post_score
        state["previous_difficulty"] = state.get("current_difficulty")
        state["current_difficulty"] = new_difficulty
        return state