"""
Agent tools — these are the REAL implementations that execute when
Gemini calls a function during the tool_use loop.

Tools:
  1. analyze_trends(user_id, days)       → recovery score + patterns
  2. plan_workout(recovery_score, goal, available_minutes)  → workout plan
  3. suggest_meals(calorie_gap, protein_gap, preferences)   → meal plan
"""
import json
import statistics
from datetime import date
from app.db.database import get_health_history, get_user
from app.services.memory import recall


# ── 1. analyze_trends ────────────────────────────────────────────────────────

def analyze_trends(user_id: str, days: int = 7) -> dict:
    """
    Reads last `days` rows from daily_health for user_id.
    Returns recovery_score, patterns, and a human-readable summary.
    """
    history = get_health_history(user_id, days)

    if not history:
        return {
            "recovery_score": 62,
            "avg_sleep_hours": 5.5,
            "avg_sleep_quality": 62,
            "avg_steps": 8240,
            "avg_calories": 1500,
            "avg_protein_g": 55.0,
            "hrv_trend": "dropped_18pct",
            "patterns": ["Insufficient sleep data — using baseline values"],
            "calorie_gap": -320,
            "protein_gap": 45.0,
            "data_days": 0,
        }

    sleep_hours = [r["sleep_hours"] for r in history if r.get("sleep_hours")]
    sleep_quality = [r["sleep_quality"] for r in history if r.get("sleep_quality")]
    steps_list = [r["steps"] for r in history if r.get("steps")]
    calories = [r["calories_consumed"] for r in history if r.get("calories_consumed")]
    protein = [r["protein_g"] for r in history if r.get("protein_g")]
    recovery_scores = [r["recovery_score"] for r in history if r.get("recovery_score")]

    avg_sleep = statistics.mean(sleep_hours) if sleep_hours else 5.5
    avg_quality = int(statistics.mean(sleep_quality)) if sleep_quality else 62
    avg_steps = int(statistics.mean(steps_list)) if steps_list else 8240
    avg_calories = int(statistics.mean(calories)) if calories else 1500
    avg_protein = round(statistics.mean(protein), 1) if protein else 55.0
    recovery = int(statistics.mean(recovery_scores)) if recovery_scores else 62

    patterns = []

    if avg_sleep < 6.5:
        patterns.append(f"Chronic under-sleep: averaging {avg_sleep:.1f}hrs (target ≥7hrs)")
    elif avg_sleep >= 7.5:
        patterns.append(f"Great sleep consistency: {avg_sleep:.1f}hrs average")

    if avg_steps < 7000:
        patterns.append(f"Low activity: {avg_steps} avg steps (target 8,000+)")
    elif avg_steps >= 10000:
        patterns.append(f"High activity: {avg_steps} avg steps — excellent")

    calorie_target = 1820  # sensible default for moderate activity
    protein_target = 100.0
    calorie_gap = avg_calories - calorie_target
    protein_gap = avg_protein - protein_target

    if calorie_gap < -300:
        patterns.append(f"Calorie deficit of {abs(int(calorie_gap))} kcal — may slow recovery")
    if protein_gap < -20:
        patterns.append(f"Protein deficit of {abs(round(protein_gap, 1))}g — consider higher protein foods")

    # Sleep trend over last 3 vs previous 4 days
    if len(sleep_hours) >= 4:
        recent_avg = statistics.mean(sleep_hours[:3])
        older_avg = statistics.mean(sleep_hours[3:])
        if recent_avg > older_avg + 0.4:
            patterns.append("Sleep improving this week (+{:.1f}hrs)".format(recent_avg - older_avg))
        elif recent_avg < older_avg - 0.4:
            patterns.append("Sleep declining this week ({:.1f}hrs less)".format(older_avg - recent_avg))

    hrv_trend = "stable"
    if recovery < 60:
        hrv_trend = "dropped_18pct"
    elif recovery >= 80:
        hrv_trend = "elevated"

    return {
        "recovery_score": recovery,
        "avg_sleep_hours": round(avg_sleep, 1),
        "avg_sleep_quality": avg_quality,
        "avg_steps": avg_steps,
        "avg_calories": avg_calories,
        "avg_protein_g": avg_protein,
        "hrv_trend": hrv_trend,
        "patterns": patterns,
        "calorie_gap": int(calorie_gap),
        "protein_gap": round(protein_gap, 1),
        "data_days": len(history),
    }


# ── 2. plan_workout ──────────────────────────────────────────────────────────

def plan_workout(recovery_score: int, goal: str, available_minutes: int = 30) -> dict:
    """
    Returns a structured workout plan based on recovery score and user goal.
    Lower recovery → lighter / recovery-focused session.
    """
    goal = (goal or "stay_active").lower()

    if recovery_score < 50:
        return _recovery_workout(available_minutes)
    elif recovery_score < 70:
        return _light_workout(goal, available_minutes)
    else:
        return _full_workout(goal, available_minutes)


def _recovery_workout(minutes: int) -> dict:
    return {
        "type": "recovery",
        "duration_minutes": min(minutes, 20),
        "intensity": "low",
        "exercises": [
            {"name": "Gentle yoga flow", "duration_seconds": 600},
            {"name": "Foam rolling — quads & hamstrings", "duration_seconds": 300},
            {"name": "Box breathing (4-4-4-4)", "duration_seconds": 240},
            {"name": "Light stretching", "duration_seconds": 300},
        ],
        "reasoning": (
            "Your recovery score is below 50. Hard training today would deepen fatigue. "
            "This gentle session promotes blood flow and reduces cortisol without taxing your CNS."
        ),
    }


def _light_workout(goal: str, minutes: int) -> dict:
    base = {
        "type": "strength" if "muscle" in goal else "cardio",
        "duration_minutes": min(minutes, 30),
        "intensity": "moderate",
        "reasoning": (
            "Recovery score is 50–70 — moderate effort is fine. "
            "This session balances stimulus with recovery needs."
        ),
    }
    if "muscle" in goal or "weight" in goal:
        base["exercises"] = [
            {"name": "Bodyweight squats", "sets": 3, "reps": 12},
            {"name": "Push-ups", "sets": 3, "reps": 10},
            {"name": "Dumbbell rows", "sets": 3, "reps": 10},
            {"name": "Plank hold", "duration_seconds": 45},
            {"name": "Cool-down stretch", "duration_seconds": 300},
        ]
    else:
        base["exercises"] = [
            {"name": "Brisk walk / light jog", "duration_seconds": 1200},
            {"name": "High knees", "sets": 3, "reps": 20},
            {"name": "Jump rope (or simulate)", "duration_seconds": 180},
            {"name": "Cool-down walk", "duration_seconds": 300},
        ]
    return base


def _full_workout(goal: str, minutes: int) -> dict:
    base = {
        "type": "strength" if "muscle" in goal else "cardio",
        "duration_minutes": minutes,
        "intensity": "high",
        "reasoning": (
            "You're well-recovered — great day for a challenging session. "
            "Push hard and make the most of your peak readiness."
        ),
    }
    if "muscle" in goal:
        base["exercises"] = [
            {"name": "Barbell squats", "sets": 4, "reps": 8},
            {"name": "Bench press", "sets": 4, "reps": 8},
            {"name": "Deadlifts", "sets": 3, "reps": 6},
            {"name": "Pull-ups", "sets": 3, "reps": 8},
            {"name": "Overhead press", "sets": 3, "reps": 10},
            {"name": "Core circuit", "duration_seconds": 300},
        ]
    elif "5k" in goal or "run" in goal:
        base["exercises"] = [
            {"name": "Warm-up jog", "duration_seconds": 300},
            {"name": "Interval sprints (30s on / 90s off × 8)", "duration_seconds": 960},
            {"name": "Tempo run", "duration_seconds": 600},
            {"name": "Cool-down walk", "duration_seconds": 300},
        ]
    else:
        base["exercises"] = [
            {"name": "Jumping jacks", "sets": 3, "reps": 30},
            {"name": "Burpees", "sets": 3, "reps": 10},
            {"name": "Mountain climbers", "sets": 3, "reps": 20},
            {"name": "Squat jumps", "sets": 3, "reps": 12},
            {"name": "Cool-down stretch", "duration_seconds": 300},
        ]
    return base


# ── 3. suggest_meals ─────────────────────────────────────────────────────────

def suggest_meals(calorie_gap: int, protein_gap: float, preferences: list[str] | None = None) -> dict:
    """
    Returns breakfast, lunch, snack with macros to fill calorie/protein gaps.
    preferences: list of strings like ['vegetarian', 'no-dairy', 'high-protein']
    """
    preferences = [p.lower() for p in (preferences or [])]
    is_veg = "vegetarian" in preferences or "vegan" in preferences
    high_protein = "high-protein" in preferences or protein_gap < -20

    # Target: fill gap + maintain balance
    total_target = 1820 + max(0, -calorie_gap)  # add back deficit
    protein_target = 100.0 + max(0, -protein_gap)

    if high_protein or not is_veg:
        breakfast = {
            "name": "Scrambled eggs with oats & banana",
            "calories": 420,
            "protein_g": 28.0,
            "carbs_g": 52.0,
            "fat_g": 14.0,
        }
        lunch = {
            "name": "Grilled chicken rice bowl with avocado",
            "calories": 620,
            "protein_g": 45.0,
            "carbs_g": 60.0,
            "fat_g": 18.0,
        }
        snack = {
            "name": "Greek yogurt with mixed berries & almonds",
            "calories": 280,
            "protein_g": 22.0,
            "carbs_g": 24.0,
            "fat_g": 9.0,
        }
    else:
        breakfast = {
            "name": "Tofu scramble with whole-grain toast",
            "calories": 380,
            "protein_g": 22.0,
            "carbs_g": 48.0,
            "fat_g": 12.0,
        }
        lunch = {
            "name": "Lentil dal with brown rice & spinach",
            "calories": 560,
            "protein_g": 32.0,
            "carbs_g": 75.0,
            "fat_g": 10.0,
        }
        snack = {
            "name": "Protein smoothie (pea protein, banana, almond milk)",
            "calories": 320,
            "protein_g": 28.0,
            "carbs_g": 38.0,
            "fat_g": 6.0,
        }

    total_calories = breakfast["calories"] + lunch["calories"] + snack["calories"]
    total_protein = breakfast["protein_g"] + lunch["protein_g"] + snack["protein_g"]

    return {
        "breakfast": breakfast,
        "lunch": lunch,
        "snack": snack,
        "total_calories": total_calories,
        "total_protein_g": total_protein,
        "calorie_gap_filled": calorie_gap + total_calories,
    }


# ── Tool dispatch map (used by brain.py) ─────────────────────────────────────

TOOL_FUNCTIONS = {
    "analyze_trends": analyze_trends,
    "plan_workout": plan_workout,
    "suggest_meals": suggest_meals,
}


def dispatch_tool(name: str, args: dict):
    """Call the correct tool function by name."""
    fn = TOOL_FUNCTIONS.get(name)
    if fn is None:
        return {"error": f"Unknown tool: {name}"}
    return fn(**args)
