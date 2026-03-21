"""
POST /api/onboarding — save user profile on first launch.
"""
import uuid
from fastapi import APIRouter, HTTPException
from app.models.user import UserProfileCreate
from app.db.database import upsert_user, get_user

router = APIRouter()


@router.post("/onboarding", status_code=201)
async def onboard_user(profile: UserProfileCreate):
    """
    Creates or updates a user profile.
    Returns the assigned user_id so the app can persist it locally.
    """
    import json

    # Generate a deterministic ID from name to make re-runs idempotent in demo mode
    user_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, profile.name.lower().strip()))

    upsert_user({
        "user_id": user_id,
        "name": profile.name,
        "age": profile.age,
        "weight_kg": profile.weight_kg,
        "height_cm": profile.height_cm,
        "goal": profile.goal,
        "activity_level": profile.activity_level,
        "dietary_preferences": json.dumps(profile.dietary_preferences),
        "google_fit_connected": int(profile.google_fit_connected),
        "sleep_tracker_connected": int(profile.sleep_tracker_connected),
        "nutrition_connected": int(profile.nutrition_connected),
    })

    return {
        "user_id": user_id,
        "name": profile.name,
        "message": f"Welcome to FitBrain, {profile.name}! Your profile is set up.",
    }


@router.get("/onboarding/{user_id}")
async def get_profile(user_id: str):
    """Fetch an existing user profile."""
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
