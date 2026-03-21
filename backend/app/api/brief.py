"""
GET /api/brief/{user_id} — triggers the Gemini agent and returns a DailyBrief.

Caching: if a brief already exists in SQLite for today, returns it instantly
(no extra LLM call). This makes the app snappy after the 6:30am scheduler runs.
"""
import json
from datetime import date
from fastapi import APIRouter, HTTPException, BackgroundTasks

from app.agent.brain import run_agent
from app.db.database import get_brief, get_user

router = APIRouter()


@router.get("/brief/{user_id}")
async def get_daily_brief(user_id: str, refresh: bool = False):
    """
    Returns today's DailyBrief.
    - If cached (scheduler already ran), returns instantly.
    - If not cached (or refresh=True), triggers agent and waits.
    """
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    today = str(date.today())

    if not refresh:
        cached = get_brief(user_id, today)
        if cached:
            return json.loads(cached)

    try:
        brief = await run_agent(user_id)
        return brief
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(e)}"
        )
