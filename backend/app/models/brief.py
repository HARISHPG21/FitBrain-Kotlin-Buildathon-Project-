from pydantic import BaseModel
from typing import Optional
from datetime import date


class SleepData(BaseModel):
    hours: float
    quality: int  # 0–100
    deep_sleep_hours: float
    status: str  # "low" | "fair" | "good"
    source: str = "mock"


class StepsData(BaseModel):
    count: int
    calories_burned: int
    active_minutes: int
    heart_rate_avg: int
    status: str  # "low" | "good" | "great"
    source: str = "mock"


class WorkoutExercise(BaseModel):
    name: str
    sets: Optional[int] = None
    reps: Optional[int] = None
    duration_seconds: Optional[int] = None
    notes: Optional[str] = None


class WorkoutPlan(BaseModel):
    type: str  # "strength" | "cardio" | "recovery" | "rest"
    duration_minutes: int
    intensity: str  # "low" | "moderate" | "high"
    exercises: list[WorkoutExercise]
    reasoning: str


class MealItem(BaseModel):
    name: str
    calories: int
    protein_g: float
    carbs_g: float
    fat_g: float


class MealPlan(BaseModel):
    breakfast: MealItem
    lunch: MealItem
    snack: MealItem
    total_calories: int
    total_protein_g: float


class DailyBrief(BaseModel):
    user_name: str
    date: str
    agent_insight: str
    sleep: SleepData
    steps: StepsData
    calorie_gap: int
    recovery_score: int
    workout: WorkoutPlan
    meals: MealPlan
    weekly_note: str


class WeeklySummary(BaseModel):
    avg_sleep_hours: float
    avg_sleep_quality: int
    avg_steps: int
    avg_calories_consumed: int
    workouts_completed: int
    current_streak_days: int
    weekly_note: str
