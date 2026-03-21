from pydantic import BaseModel
from typing import Optional
from app.models.brief import WorkoutPlan, WorkoutExercise


class WorkoutRequest(BaseModel):
    user_id: str
    recovery_score: Optional[int] = None
    available_minutes: int = 30
