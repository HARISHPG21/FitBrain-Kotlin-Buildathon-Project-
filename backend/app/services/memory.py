"""
Persistent agent memory — stores learned preferences, feedback patterns,
and weekly trends in SQLite so the agent gets smarter over time.
"""
import json
from app.db.database import set_memory, get_memory


def remember(user_id: str, key: str, value) -> None:
    """Persist a value under a named key for this user."""
    set_memory(user_id, key, json.dumps(value))


def recall(user_id: str, key: str, default=None):
    """Retrieve a stored value; returns default if not found."""
    raw = get_memory(user_id, key)
    if raw is None:
        return default
    return json.loads(raw)


def remember_feedback(user_id: str, rating: int, comment: str | None) -> None:
    """Accumulate feedback so agent can adapt tone/intensity."""
    history = recall(user_id, "feedback_history", [])
    history.append({"rating": rating, "comment": comment})
    # Keep last 20 feedbacks
    remember(user_id, "feedback_history", history[-20:])
    avg = sum(f["rating"] for f in history) / len(history)
    remember(user_id, "avg_feedback_rating", round(avg, 2))


def get_agent_context(user_id: str) -> dict:
    """Return a summary dict the agent can include in its system prompt."""
    return {
        "avg_feedback_rating": recall(user_id, "avg_feedback_rating", 3.0),
        "preferred_workout_type": recall(user_id, "preferred_workout_type"),
        "dietary_notes": recall(user_id, "dietary_notes"),
        "weekly_sleep_trend": recall(user_id, "weekly_sleep_trend"),
    }
