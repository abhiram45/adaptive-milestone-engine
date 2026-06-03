from typing import List, Optional
from pydantic import BaseModel


class BranchSelectRequest(BaseModel):
    branch: str


class LearnerStateResponse(BaseModel):
    topic: str
    current_level: int
    target_milestone: Optional[int] = None
    strengths: List[str] = []
    weaknesses: List[str] = []
    improvement_areas: List[str] = []
    selected_branch: Optional[str] = None
    completed_nodes: List[str] = []
    branch_history: List[str] = []
    phase: str