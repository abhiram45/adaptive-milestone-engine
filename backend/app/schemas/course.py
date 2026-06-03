from pydantic import BaseModel


class StartCourseRequest(BaseModel):
    topic: str


class StartCourseResponse(BaseModel):
    status: str
    topic: str
    next_step: str
    quiz_id: str


class SetMilestoneRequest(BaseModel):
    target_level: int


class SetMilestoneResponse(BaseModel):
    status: str
    current_level: int
    target_level: int
    next_step: str