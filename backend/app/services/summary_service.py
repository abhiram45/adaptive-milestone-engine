from adaptive.learner_profile_manager import LearnerProfileManager


def get_course_summary() -> dict:
    profile = LearnerProfileManager.load()
    
    # Grab latest milestone from history
    history = profile.get("milestone_history", [])
    latest_milestone = history[-1] if history else {}
    
    return {
        "topic": profile.get("topic"),
        "current_level": profile.get("current_level"),
        "selected_branch": profile.get("selected_branch"),
        "completed_nodes": profile.get("completed_nodes", []),
        "latest_milestone": latest_milestone,
        "milestone_history": history,
    }