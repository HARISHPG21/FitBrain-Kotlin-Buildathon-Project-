"""
Google Fit service — HYBRID pattern.
USE_MOCK_DATA=true  → returns realistic hardcoded data (buildathon / demo).
USE_MOCK_DATA=false → calls the real Google Fit REST API.
"""
import httpx
from app.config import settings
from app.db.database import get_user

GOOGLE_FIT_BASE = "https://www.googleapis.com/fitness/v1/users/me"

# Realistic mock values
_MOCK_STEPS = {
    "steps": 8240,
    "calories_burned": 420,
    "active_minutes": 45,
    "heart_rate_avg": 72,
    "source": "mock",
}


async def get_steps(user_id: str) -> dict:
    if settings.USE_MOCK_DATA:
        return _MOCK_STEPS

    user = get_user(user_id)
    if not user or not user.get("google_access_token"):
        return {**_MOCK_STEPS, "source": "mock_fallback"}

    headers = {"Authorization": f"Bearer {user['google_access_token']}"}
    async with httpx.AsyncClient(timeout=10) as client:
        # Aggregate step count dataset
        resp = await client.get(
            f"{GOOGLE_FIT_BASE}/dataSources/derived:com.google.step_count.delta"
            ":com.google.android.gms:estimated_steps/datasets/0-99999999999999999",
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()

    total_steps = sum(
        p["value"][0]["intVal"]
        for ds in data.get("point", [])
        for p in [ds]
        if p.get("value")
    )

    return {
        "steps": total_steps,
        "calories_burned": int(total_steps * 0.05),
        "active_minutes": int(total_steps / 100),
        "heart_rate_avg": 72,
        "source": "google_fit",
    }


async def get_activity_summary(user_id: str) -> dict:
    """Returns combined activity data for a user."""
    return await get_steps(user_id)
