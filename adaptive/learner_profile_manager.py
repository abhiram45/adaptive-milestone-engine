import json
from pathlib import Path
from typing import Any, Dict, List
from backend.app.core.paths import LEARNER_PROFILE_PATH

MAX_ALLOWED_JUMP = 2  # Max level step allowed per milestone

class LearnerProfileManager:
    @staticmethod
    def build_initial_profile(
        topic: str,
        current_level: int,
        strengths: List[str],
        weaknesses: List[str],
        improvement_areas: List[str],
    ) -> Dict[str, Any]:
        return {
            "topic": topic,
            "current_level": current_level,
            "target_milestone": None,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "improvement_areas": improvement_areas,
            "milestone_history": [],
            "selected_branch": "youtube",  # default
            "completed_nodes": [],
            "branch_history": [],
        }

    @staticmethod
    def save(profile: Dict[str, Any]) -> None:
        out_path = Path(str(LEARNER_PROFILE_PATH))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=2, ensure_ascii=False)

        # Synchronize to learner_state.json for backward compatibility with stage scripts
        try:
            from backend.app.core.paths import LEARNER_STATE_PATH
            state_path = Path(str(LEARNER_STATE_PATH))
            state_path.parent.mkdir(parents=True, exist_ok=True)
            
            state_data = {
                "topic": profile.get("topic"),
                "quiz_id": "diagnostic_milestone",
                "initial_score": profile.get("initial_score", 0.0),
                "current_difficulty": profile.get("target_milestone") or profile.get("current_level", 1),
                "selected_branch": profile.get("selected_branch", "youtube"),
                "completed_nodes": profile.get("completed_nodes", []),
                "branch_history": profile.get("branch_history", []),
            }
            with open(state_path, "w", encoding="utf-8") as f:
                json.dump(state_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[LearnerProfileManager] Sync to learner_state failed: {e}")

    @staticmethod
    def load() -> Dict[str, Any]:
        with open(str(LEARNER_PROFILE_PATH), "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def exists() -> bool:
        return Path(str(LEARNER_PROFILE_PATH)).exists()

    @staticmethod
    def set_target_milestone(profile: Dict[str, Any], target_level: int) -> Dict[str, Any]:
        current_level = profile["current_level"]
        jump = target_level - current_level
        
        if jump > MAX_ALLOWED_JUMP:
            raise ValueError(
                f"Smooth learning curve constraint violated: You cannot select a milestone "
                f"that is more than {MAX_ALLOWED_JUMP} levels higher than your current level ({current_level})."
            )
        
        profile["target_milestone"] = target_level
        return profile

    @staticmethod
    def add_milestone_result(
        profile: Dict[str, Any],
        post_score: float,
        new_evaluated_level: int,
    ) -> Dict[str, Any]:
        target = profile.get("target_milestone")
        current = profile.get("current_level")
        
        history_item = {
            "milestone_id": len(profile.get("milestone_history", [])) + 1,
            "start_level": current,
            "target_level": target,
            "post_score": post_score,
            "completed": True,
        }
        
        profile["milestone_history"].append(history_item)
        
        # Update current level and reset target
        profile["current_level"] = new_evaluated_level
        profile["target_milestone"] = None
        profile["completed_nodes"] = []  # reset for next milestone
        
        return profile
