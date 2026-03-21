"""
Nutrition service — HYBRID pattern.
USE_MOCK_DATA=true  → realistic hardcoded nutrition data.
USE_MOCK_DATA=false → calls a real nutrition-tracking API (e.g. MyFitnessPal / Cronometer).
"""
import httpx
from app.config import settings
from app.db.database import get_user

# Mock: showing a deficit day (low protein, low calories) to drive agent advice
_MOCK_NUTRITION = {
    "calories_consumed": 1500,
    "protein_g": 55.0,
    "carbs_g": 180.0,
    "fat_g": 48.0,
    "hrv_score": 58,          # HRV dropped ~18% from baseline of ~70
    "recovery_score": 62,
    "source": "mock",
}

CRONOMETER_BASE = "https://cronometer.com/api"


async def get_nutrition(user_id: str) -> dict:
    if settings.USE_MOCK_DATA:
        return _MOCK_NUTRITION

    user = get_user(user_id)
    if not user or not user.get("google_access_token"):
        return {**_MOCK_NUTRITION, "source": "mock_fallback"}

    # Example: Generic nutrition API call
    headers = {"Authorization": f"Bearer {user['google_access_token']}"}
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            f"{CRONOMETER_BASE}/diary",
            headers=headers,
            params={"date": "today"},
        )
        resp.raise_for_status()
        data = resp.json()

    nutrients = data.get("nutrients", {})
    calories = nutrients.get("energy", 1500)
    protein = nutrients.get("protein", 55.0)
    carbs = nutrients.get("carbohydrates", 180.0)
    fat = nutrients.get("fat", 48.0)
    recovery = _compute_recovery(protein, calories)

    return {
        "calories_consumed": int(calories),
        "protein_g": round(protein, 1),
        "carbs_g": round(carbs, 1),
        "fat_g": round(fat, 1),
        "hrv_score": 58,
        "recovery_score": recovery,
        "source": "cronometer",
    }


def _compute_recovery(protein_g: float, calories: int) -> int:
    """Simple heuristic: low protein + low calories → lower recovery score."""
    score = 70
    if protein_g < 60:
        score -= 8
    if calories < 1600:
        score -= 5
    return max(30, min(100, score))
