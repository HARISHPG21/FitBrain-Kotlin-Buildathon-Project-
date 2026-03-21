"""
GET  /api/workout/{user_id}  — today's workout plan
GET  /api/meals/{user_id}    — today's meal suggestions
POST /api/feedback/{user_id} — save user feedback
"""
import json
from datetime import date
from fastapi import APIRouter, HTTPException

from app.agent.tools import plan_workout, suggest_meals, analyze_trends
from app.db.database import get_user, get_brief, save_feedback as db_save_feedback
from app.models.user import UserFeedback
from app.services.memory import remember_feedback

router = APIRouter()


# ── Workout ──────────────────────────────────────────────────────────────────

@router.get("/workout/{user_id}")
async def get_workout(user_id: str):
    """
    Returns today's workout plan.
    Prefers the plan embedded in the cached DailyBrief;
    falls back to generating one directly from trends.
    """
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    today = str(date.today())
    cached = get_brief(user_id, today)
    if cached:
        brief = json.loads(cached)
        return brief.get("workout", {})

    # No brief yet — generate standalone workout
    trends = analyze_trends(user_id)
    workout = plan_workout(
        recovery_score=trends["recovery_score"],
        goal=user.get("goal", "stay_active"),
        available_minutes=30,
    )
    return workout


# ── Meals ────────────────────────────────────────────────────────────────────

@router.get("/meals/{user_id}")
async def get_meals(user_id: str):
    """
    Returns today's meal plan.
    Prefers the plan embedded in the cached DailyBrief;
    falls back to generating one directly from trends.
    """
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    today = str(date.today())
    cached = get_brief(user_id, today)
    if cached:
        brief = json.loads(cached)
        return brief.get("meals", {})

    # No brief yet — generate standalone meals
    trends = analyze_trends(user_id)
    prefs = json.loads(user.get("dietary_preferences", "[]"))
    meals = suggest_meals(
        calorie_gap=trends["calorie_gap"],
        protein_gap=trends["protein_gap"],
        preferences=prefs,
    )
    return meals


# ── Feedback ─────────────────────────────────────────────────────────────────

@router.post("/feedback/{user_id}", status_code=201)
async def save_feedback(user_id: str, feedback: UserFeedback):
    """
    Saves user feedback and updates the agent memory so future
    briefs can adapt tone and intensity accordingly.
    """
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db_save_feedback(
        user_id=user_id,
        rating=feedback.rating,
        comment=feedback.comment,
        brief_date=feedback.brief_date,
    )
    remember_feedback(user_id, feedback.rating, feedback.comment)

    return {
        "message": "Feedback saved. FitBrain will learn from this.",
        "rating": feedback.rating,
    }
