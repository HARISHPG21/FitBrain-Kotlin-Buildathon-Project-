from pydantic import BaseModel
from typing import Optional
from app.models.brief import MealPlan, MealItem


class MealRequest(BaseModel):
    user_id: str
    calorie_gap: Optional[int] = None
    protein_gap: Optional[float] = None
