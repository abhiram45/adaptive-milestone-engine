from typing import Any, Dict
from adaptive.learner_profile_manager import LearnerProfileManager


def load_learner_profile() -> Dict[str, Any]:
    return LearnerProfileManager.load()


def save_learner_profile(profile: Dict[str, Any]) -> None:
    LearnerProfileManager.save(profile)


def infer_phase(profile: Dict[str, Any]) -> str:
    # If a post score was achieved in the latest milestone, we might show a milestone report/loop.
    # But let's look at the flow:
    # 1. Started: Quiz is generated, taking diagnostic.
    # 2. Diagnostic submitted: profile created, target milestone is None -> "milestone_selection".
    # 3. Target milestone selected, graph generated -> "learning_path_ready".
    # 4. Branch selected -> "branch_selected".
    # 5. Course completed/Post quiz completed -> "completed" (navigates to summary).
    if not profile.get("topic"):
        return "started"
        
    history = profile.get("milestone_history", [])
    if history and history[-1].get("completed") and profile.get("target_milestone") is None:
        # User completed previous milestone, needs to select next milestone!
        return "milestone_selection"

    if profile.get("target_milestone") is None:
        return "milestone_selection"

    if profile.get("selected_branch") and len(profile.get("completed_nodes", [])) == 0:
        return "branch_selected"
        
    return "learning_path_ready"