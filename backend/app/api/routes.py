"""
GET /api/progress/{user_id} — 7-day summary with weekly note.
"""
import json
from datetime import date
from fastapi import APIRouter, HTTPException

from app.db.database import get_health_history, get_user, get_brief
from app.agent.tools import analyze_trends
from app.agent.prompts import PROGRESS_NOTE_TEMPLATE
from app.config import settings

router = APIRouter()


@router.get("/progress/{user_id}")
async def get_progress(user_id: str):
    """
    Returns a 7-day summary: avg sleep, steps, calories, workout streak,
    and a Gemini-generated weekly_note (or fallback if no API key).
    """
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    trends = analyze_trends(user_id, days=7)
    history = get_health_history(user_id, days=7)

    # Count days with any step data as "workout completed" (rough proxy)
    workouts_done = sum(
        1 for r in history
        if r.get("active_minutes", 0) >= 20
    )

    # Streak: consecutive days with ≥6hrs sleep OR ≥7000 steps
    streak = 0
    for r in history:
        if (r.get("sleep_hours", 0) >= 6 or r.get("steps", 0) >= 7000):
            streak += 1
        else:
            break

    # Try to get weekly_note from today's brief first
    weekly_note = ""
    today = str(date.today())
    cached = get_brief(user_id, today)
    if cached:
        brief = json.loads(cached)
        weekly_note = brief.get("weekly_note", "")

    if not weekly_note:
        weekly_note = _generate_weekly_note(user["name"], trends, settings)

    return {
        "user_name": user["name"],
        "period": f"Last {len(history)} days",
        "avg_sleep_hours": trends["avg_sleep_hours"],
        "avg_sleep_quality": trends["avg_sleep_quality"],
        "avg_steps": trends["avg_steps"],
        "avg_calories_consumed": trends["avg_calories"],
        "workouts_completed": workouts_done,
        "current_streak_days": streak,
        "recovery_score": trends["recovery_score"],
        "calorie_gap": trends["calorie_gap"],
        "patterns": trends["patterns"],
        "weekly_note": weekly_note,
    }


def _generate_weekly_note(user_name: str, trends: dict, cfg) -> str:
    """
    Call Gemini to generate a motivating weekly note.
    Falls back to a rule-based note if the API key is not set.
    """
    if not cfg.GEMINI_API_KEY:
        return _fallback_note(trends)

    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=cfg.GEMINI_API_KEY)
        prompt = PROGRESS_NOTE_TEMPLATE.format(
            user_name=user_name,
            summary_json=json.dumps(trends, indent=2),
        )
        resp = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=prompt,
            config=types.GenerateContentConfig(temperature=1.0),
        )
        return resp.text.strip()
    except Exception:
        return _fallback_note(trends)


def _fallback_note(trends: dict) -> str:
    rs = trends.get("recovery_score", 62)
    sleep = trends.get("avg_sleep_hours", 5.5)
    if rs >= 75 and sleep >= 7.0:
        return "Brilliant week — your sleep and recovery are trending upward. Keep the momentum!"
    elif rs >= 60:
        return "Solid effort this week. Focus on consistent sleep to unlock your next performance level."
    else:
        return "Recovery has been challenging — prioritise sleep and nutrition to bounce back stronger."
