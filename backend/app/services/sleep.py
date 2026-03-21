"""
Sleep service — HYBRID pattern.
USE_MOCK_DATA=true  → realistic hardcoded sleep data.
USE_MOCK_DATA=false → calls a real sleep-tracker API (e.g. Oura / Fitbit).
"""
import httpx
from app.config import settings
from app.db.database import get_user

# Realistic mock (suboptimal — triggers lighter-workout recommendation)
_MOCK_SLEEP = {
    "hours": 5.5,
    "quality": 62,
    "deep_sleep_hours": 1.2,
    "status": "low",
    "source": "mock",
}

OURA_BASE = "https://api.ouraring.com/v2/usercollection"


async def get_sleep(user_id: str) -> dict:
    if settings.USE_MOCK_DATA:
        return _MOCK_SLEEP

    user = get_user(user_id)
    if not user or not user.get("google_access_token"):
        return {**_MOCK_SLEEP, "source": "mock_fallback"}

    # Example: Oura Ring REST API
    headers = {"Authorization": f"Bearer {user['google_access_token']}"}
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            f"{OURA_BASE}/sleep",
            headers=headers,
            params={"start_date": "today", "end_date": "today"},
        )
        resp.raise_for_status()
        data = resp.json()

    sessions = data.get("data", [])
    if not sessions:
        return {**_MOCK_SLEEP, "source": "oura_empty"}

    latest = sessions[-1]
    total_seconds = latest.get("total_sleep_duration", 0)
    hours = round(total_seconds / 3600, 1)
    quality = latest.get("sleep_score", 62)
    deep_s = latest.get("deep_sleep_duration", 0)

    status = "good" if quality >= 75 else ("fair" if quality >= 55 else "low")

    return {
        "hours": hours,
        "quality": quality,
        "deep_sleep_hours": round(deep_s / 3600, 1),
        "status": status,
        "source": "oura",
    }
