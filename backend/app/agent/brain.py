"""
FitBrain Agent Brain — powered by Google Gemini gemini-3-flash-preview.

Uses the NEW google-genai SDK (from google import genai) with native
function calling to:
  1. analyze_trends  → recovery score + health patterns
  2. plan_workout    → personalised workout plan
  3. suggest_meals   → meal plan to fill calorie/protein gaps

Then synthesises everything into a DailyBrief JSON object.
"""
import json
import asyncio
import logging
from datetime import date

from google import genai
from google.genai import types

from app.config import settings
from app.agent.prompts import AGENT_SYSTEM_PROMPT, BRIEF_USER_TEMPLATE
from app.agent.tools import dispatch_tool
from app.db.database import get_user, upsert_daily_health, save_brief
from app.services.google_fit import get_activity_summary
from app.services.sleep import get_sleep
from app.services.nutrition import get_nutrition
from app.services.memory import get_agent_context

logger = logging.getLogger(__name__)

# ── Model ─────────────────────────────────────────────────────────────────────
# gemini-3-flash-preview: "Pro-level intelligence at Flash speed and pricing"
# Supports native function calling + built-in thinking.
GEMINI_MODEL = "gemini-3-flash-preview"

# ── Tool declarations (new google-genai SDK style) ────────────────────────────

_TOOLS = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="analyze_trends",
            description=(
                "Reads the user's last N days of health data from the database. "
                "Returns recovery_score (0-100), avg sleep, avg steps, calorie_gap, "
                "protein_gap, HRV trend, and a list of detected patterns."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "user_id": types.Schema(
                        type=types.Type.STRING,
                        description="The unique user identifier.",
                    ),
                    "days": types.Schema(
                        type=types.Type.INTEGER,
                        description="Number of past days to analyse. Default 7.",
                    ),
                },
                required=["user_id"],
            ),
        ),
        types.FunctionDeclaration(
            name="plan_workout",
            description=(
                "Generates a personalised workout plan. "
                "Adapts intensity based on recovery_score. "
                "Returns workout type, duration, exercises with sets/reps, and reasoning."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "recovery_score": types.Schema(
                        type=types.Type.INTEGER,
                        description="Recovery score 0-100 from analyze_trends.",
                    ),
                    "goal": types.Schema(
                        type=types.Type.STRING,
                        description=(
                            "User fitness goal: 'lose_weight', 'build_muscle', "
                            "'run_5k', or 'stay_active'."
                        ),
                    ),
                    "available_minutes": types.Schema(
                        type=types.Type.INTEGER,
                        description="Available workout time in minutes. Default 30.",
                    ),
                },
                required=["recovery_score", "goal"],
            ),
        ),
        types.FunctionDeclaration(
            name="suggest_meals",
            description=(
                "Generates breakfast, lunch, and snack recommendations "
                "that fill the user's calorie and protein gaps for the day. "
                "Returns each meal with name and full macros."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "calorie_gap": types.Schema(
                        type=types.Type.INTEGER,
                        description=(
                            "Difference between calories consumed and target "
                            "(negative = deficit). From analyze_trends."
                        ),
                    ),
                    "protein_gap": types.Schema(
                        type=types.Type.NUMBER,
                        description=(
                            "Difference between protein consumed and target in grams "
                            "(negative = deficit). From analyze_trends."
                        ),
                    ),
                    "preferences": types.Schema(
                        type=types.Type.ARRAY,
                        items=types.Schema(type=types.Type.STRING),
                        description="Dietary preferences e.g. ['vegetarian', 'high-protein'].",
                    ),
                },
                required=["calorie_gap", "protein_gap"],
            ),
        ),
    ]
)


# ── Main agent entry point ────────────────────────────────────────────────────

async def run_agent(user_id: str) -> dict:
    """
    Full agent pipeline for a single user.
    1. Fetch today's health data from services and persist to DB.
    2. Run the Gemini function-calling loop (sync, in thread pool).
    3. Parse and return the DailyBrief dict.
    """
    user = get_user(user_id)
    if not user:
        raise ValueError(f"User {user_id} not found.")

    today = str(date.today())

    # ── Collect today's data from all services ────────────────────────────────
    activity = await get_activity_summary(user_id)
    sleep    = await get_sleep(user_id)
    nutrition = await get_nutrition(user_id)

    upsert_daily_health({
        "user_id": user_id,
        "date": today,
        "steps": activity["steps"],
        "calories_burned": activity["calories_burned"],
        "active_minutes": activity["active_minutes"],
        "heart_rate_avg": activity["heart_rate_avg"],
        "sleep_hours": sleep["hours"],
        "sleep_quality": sleep["quality"],
        "deep_sleep_hours": sleep["deep_sleep_hours"],
        "calories_consumed": nutrition["calories_consumed"],
        "protein_g": nutrition["protein_g"],
        "carbs_g": nutrition["carbs_g"],
        "fat_g": nutrition["fat_g"],
        "hrv_score": nutrition.get("hrv_score", 58),
        "recovery_score": nutrition.get("recovery_score", 62),
        "source": activity.get("source", "mock"),
    })

    # ── Build prompts ─────────────────────────────────────────────────────────
    memory = get_agent_context(user_id)
    system_prompt = AGENT_SYSTEM_PROMPT
    if any(memory.values()):
        system_prompt += f"\n\nAgent memory for this user:\n{json.dumps(memory, indent=2)}"

    user_message = BRIEF_USER_TEMPLATE.format(
        user_name=user["name"],
        user_id=user_id,
        goal=user.get("goal", "stay_active"),
        available_minutes=30,
        preferences=json.dumps(
            json.loads(user.get("dietary_preferences", "[]"))
        ),
    )

    # ── Run Gemini loop in a thread (SDK is synchronous) ─────────────────────
    brief = await asyncio.to_thread(
        _run_gemini_loop,
        user, sleep, activity, nutrition, today,
        system_prompt, user_message,
    )

    save_brief(user_id, today, json.dumps(brief))
    return brief


# ── Gemini function-calling loop (synchronous) ────────────────────────────────

def _run_gemini_loop(
    user: dict,
    sleep: dict,
    activity: dict,
    nutrition: dict,
    today: str,
    system_prompt: str,
    user_message: str,
) -> dict:
    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools=[_TOOLS],
        temperature=1.0,  # Gemini 3 recommended default
    )

    # Maintain full conversation history so thought signatures flow correctly
    contents: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=user_message)])
    ]

    max_iterations = 10

    for _ in range(max_iterations):
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=config,
        )

        # Append the model's response to history (includes thought signatures)
        model_content = response.candidates[0].content
        contents.append(model_content)

        # Collect all function calls in this response
        function_calls = [
            part.function_call
            for part in model_content.parts
            if part.function_call and part.function_call.name
        ]

        if not function_calls:
            # No more tool calls — model has finished
            break

        # Execute each tool and build function-response parts
        tool_response_parts: list[types.Part] = []
        for fc in function_calls:
            fn_args = dict(fc.args)
            logger.info("Agent calling tool: %s(%s)", fc.name, fn_args)
            result = dispatch_tool(fc.name, fn_args)
            logger.info("Tool result: %s", json.dumps(result, default=str)[:300])

            tool_response_parts.append(
                types.Part(
                    function_response=types.FunctionResponse(
                        name=fc.name,
                        response={"result": result},
                    )
                )
            )

        # Append tool responses as a user turn (required by Gemini 3 protocol)
        contents.append(
            types.Content(role="user", parts=tool_response_parts)
        )

    # ── Parse the final model text into a DailyBrief ─────────────────────────
    raw_text = ""
    try:
        raw_text = response.text
    except Exception:
        pass

    brief = _extract_json(raw_text)
    if brief and _is_valid_brief(brief):
        return brief

    logger.warning("JSON parse failed — building fallback brief")
    return _build_fallback_brief(user, sleep, activity, nutrition, today, raw_text)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _extract_json(text: str) -> dict | None:
    if not text:
        return None
    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end == 0:
        return None
    try:
        return json.loads(text[start:end])
    except json.JSONDecodeError:
        return None


def _is_valid_brief(obj: dict) -> bool:
    required = {"user_name", "date", "agent_insight", "sleep", "steps",
                 "workout", "meals", "recovery_score"}
    return required.issubset(obj.keys())


def _build_fallback_brief(
    user: dict,
    sleep: dict,
    activity: dict,
    nutrition: dict,
    today: str,
    agent_text: str,
) -> dict:
    from app.agent.tools import analyze_trends, plan_workout, suggest_meals

    trends  = analyze_trends(user["user_id"])
    workout = plan_workout(
        recovery_score=trends["recovery_score"],
        goal=user.get("goal", "stay_active"),
        available_minutes=30,
    )
    meals = suggest_meals(
        calorie_gap=trends["calorie_gap"],
        protein_gap=trends["protein_gap"],
        preferences=json.loads(user.get("dietary_preferences", "[]")),
    )

    sleep_status = "good" if sleep["quality"] >= 75 else ("fair" if sleep["quality"] >= 55 else "low")
    steps_status = "great" if activity["steps"] >= 10000 else ("good" if activity["steps"] >= 7000 else "low")

    insight = (
        agent_text[:300]
        if len(agent_text) > 20
        else (
            f"You slept {sleep['hours']}hrs with a quality score of {sleep['quality']}%. "
            f"Recovery score: {trends['recovery_score']}%. "
            f"{'A lighter workout is recommended today.' if trends['recovery_score'] < 70 else 'You are ready for a strong session today.'}"
        )
    )

    return {
        "user_name": user["name"],
        "date": today,
        "agent_insight": insight,
        "sleep": {
            "hours": sleep["hours"],
            "quality": sleep["quality"],
            "deep_sleep_hours": sleep["deep_sleep_hours"],
            "status": sleep_status,
            "source": sleep.get("source", "mock"),
        },
        "steps": {
            "count": activity["steps"],
            "calories_burned": activity["calories_burned"],
            "active_minutes": activity["active_minutes"],
            "heart_rate_avg": activity["heart_rate_avg"],
            "status": steps_status,
            "source": activity.get("source", "mock"),
        },
        "calorie_gap": trends["calorie_gap"],
        "recovery_score": trends["recovery_score"],
        "workout": workout,
        "meals": {
            "breakfast": meals["breakfast"],
            "lunch": meals["lunch"],
            "snack": meals["snack"],
            "total_calories": meals["total_calories"],
            "total_protein_g": meals["total_protein_g"],
        },
        "weekly_note": (
            "Keep going — consistency is the most powerful health habit you can build."
            if not trends["patterns"]
            else trends["patterns"][0]
        ),
    }
