from typing import Any, Dict, List
from pydantic import BaseModel


class LearningPathResponse(BaseModel):
    topic: str
    current_level: int
    target_level: int
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    suggested_order: List[str]