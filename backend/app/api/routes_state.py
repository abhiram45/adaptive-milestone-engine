from fastapi import APIRouter

from adaptive.branch_selector import BranchSelector
from backend.app.schemas.state import BranchSelectRequest, LearnerStateResponse
from backend.app.services.state_service import infer_phase, load_learner_profile, save_learner_profile

router = APIRouter(prefix="/state", tags=["state"])


@router.get("", response_model=LearnerStateResponse)
def get_state_route():
    profile = load_learner_profile()
    return {
        "topic": profile.get("topic"),
        "current_level": profile.get("current_level", 1),
        "target_milestone": profile.get("target_milestone"),
        "strengths": profile.get("strengths", []),
        "weaknesses": profile.get("weaknesses", []),
        "improvement_areas": profile.get("improvement_areas", []),
        "selected_branch": profile.get("selected_branch"),
        "completed_nodes": profile.get("completed_nodes", []),
        "branch_history": profile.get("branch_history", []),
        "phase": infer_phase(profile),
    }


@router.post("/branch")
def select_branch_route(payload: BranchSelectRequest):
    profile = load_learner_profile()
    branch = BranchSelector.validate_branch(payload.branch)
    profile["selected_branch"] = branch
    profile.setdefault("branch_history", []).append(branch)
    save_learner_profile(profile)
    return {
        "status": "ok",
        "selected_branch": branch,
        "next_step": f"{branch}_branch",
    }