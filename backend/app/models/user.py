from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserProfile(BaseModel):
    user_id: str
    name: str
    age: int
    weight_kg: float
    height_cm: float
    goal: str  # "lose_weight" | "build_muscle" | "run_5k" | "stay_active"
    activity_level: str = "moderate"  # "sedentary" | "moderate" | "active"
    dietary_preferences: list[str] = []
    google_fit_connected: bool = False
    sleep_tracker_connected: bool = False
    nutrition_connected: bool = False
    google_access_token: Optional[str] = None
    created_at: Optional[datetime] = None


class UserProfileCreate(BaseModel):
    """
    Mobile clients may omit age/weight/height/goal when using app defaults
    (Ktor JSON often skips fields equal to Kotlin defaults unless encodeDefaults is on).
    """

    name: str
    age: int = 25
    weight_kg: float = 70.0
    height_cm: float = 175.0
    goal: str = "stay_active"
    activity_level: str = "moderate"
    dietary_preferences: list[str] = []
    google_fit_connected: bool = False
    sleep_tracker_connected: bool = False
    nutrition_connected: bool = False


class UserFeedback(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None
    brief_date: Optional[str] = None
