# FitBrain 🧠💪

> **Your personal health OS** — an AI agent that analyses sleep, activity, and nutrition data every morning and delivers a personalised daily brief.

Built for a buildathon. Powered by **Google Gemini `gemini-3-flash-preview`** (Pro-level intelligence at Flash speed).

---

## Architecture

```
FitBrain/
├── backend/          ← FastAPI + SQLite + Gemini + APScheduler
└── frontend/         ← Kotlin Compose Multiplatform (Android, iOS, Web, Desktop)
```

---

## Backend Setup

### 1. Prerequisites
- Python 3.12+
- A free Gemini API key → [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

### 2. Install dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
# Open .env and add your GEMINI_API_KEY
```

### 4. Run the server
```bash
uvicorn main:app --reload --port 8000
```

Interactive API docs → [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Quick Demo (curl)

```bash
# 1. Onboard a user
curl -X POST http://localhost:8000/api/onboarding \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Vikram",
    "age": 28,
    "weight_kg": 72,
    "height_cm": 175,
    "goal": "build_muscle",
    "google_fit_connected": true,
    "sleep_tracker_connected": true
  }'
# → copy the user_id from the response

# 2. Get the morning brief (triggers Gemini agent)
curl http://localhost:8000/api/brief/<user_id>

# 3. Get just the workout
curl http://localhost:8000/api/workout/<user_id>

# 4. Get meal suggestions
curl http://localhost:8000/api/meals/<user_id>

# 5. Get 7-day progress summary
curl http://localhost:8000/api/progress/<user_id>

# 6. Submit feedback
curl -X POST http://localhost:8000/api/feedback/<user_id> \
  -H "Content-Type: application/json" \
  -d '{"rating": 5, "comment": "Great workout plan!"}'
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/onboarding` | Create / update user profile |
| `GET`  | `/api/onboarding/{user_id}` | Fetch user profile |
| `GET`  | `/api/brief/{user_id}` | Trigger agent → return DailyBrief |
| `GET`  | `/api/brief/{user_id}?refresh=true` | Force regenerate brief |
| `GET`  | `/api/workout/{user_id}` | Today's workout plan |
| `GET`  | `/api/meals/{user_id}` | Today's meal suggestions |
| `GET`  | `/api/progress/{user_id}` | 7-day summary + weekly note |
| `POST` | `/api/feedback/{user_id}` | Save feedback (agent learns) |

---

## DailyBrief Response Shape

```json
{
  "user_name": "Vikram",
  "date": "2026-03-21",
  "agent_insight": "You slept 5.5hrs. Recovery score 62%. Lighter workout today.",
  "sleep": { "hours": 5.5, "quality": 62, "deep_sleep_hours": 1.2, "status": "low" },
  "steps": { "count": 8240, "calories_burned": 420, "active_minutes": 45, "heart_rate_avg": 72, "status": "good" },
  "calorie_gap": -320,
  "recovery_score": 62,
  "workout": { "type": "recovery", "duration_minutes": 20, "intensity": "low", "exercises": [...], "reasoning": "..." },
  "meals": { "breakfast": {...}, "lunch": {...}, "snack": {...}, "total_calories": 1320, "total_protein_g": 95.0 },
  "weekly_note": "Your sleep improved 12% this week. Keep it up!"
}
```

---

## How the Gemini Agent Works

```
User request
     │
     ▼
 brain.py  ──→  collect health data (google_fit / sleep / nutrition services)
     │           persist today's reading to SQLite
     │
     ▼
 Gemini gemini-3-flash-preview  (function-calling loop)
     │
     ├── tool_call: analyze_trends(user_id, days=7)
     │       └── reads SQLite, computes recovery score + patterns
     │
     ├── tool_call: plan_workout(recovery_score, goal, available_minutes)
     │       └── returns exercises + reasoning
     │
     ├── tool_call: suggest_meals(calorie_gap, protein_gap, preferences)
     │       └── returns breakfast / lunch / snack + macros
     │
     └── final text: DailyBrief JSON
             └── cached in SQLite for instant app retrieval
```

**Model choice:** `gemini-3-flash-preview` — *"Pro-level intelligence at Flash speed and pricing"*
- Supports native function calling
- Built-in thinking (dynamic)
- $0.50 / $3 per 1M tokens
- Perfect for a health agent that runs daily

---

## Mock Data (USE_MOCK_DATA=true)

Realistic hardcoded values used for demo / buildathon:

| Metric | Value |
|--------|-------|
| Steps | 8,240 |
| Calories burned | 420 kcal |
| Active minutes | 45 min |
| Heart rate avg | 72 bpm |
| Sleep duration | 5.5 hrs |
| Sleep quality | 62% |
| Deep sleep | 1.2 hrs |
| Calories consumed | 1,500 kcal |
| Protein | 55 g |
| HRV | -18% from baseline |
| Recovery score | 62% |

Switch to `USE_MOCK_DATA=false` and add OAuth tokens to use real Google Fit / Oura data.

---

## Docker

```bash
docker-compose up --build
```

---

## Frontend Setup (Compose Multiplatform)

Prerequisites: JDK 11+ and Android SDK configured.

```bash
cd frontend
```

### Run Web Application
- **Wasm target** (faster, modern browsers):
  ```bash
  .\gradlew.bat :composeApp:wasmJsBrowserDevelopmentRun
  ```
- **JS target**:
  ```bash
  .\gradlew.bat :composeApp:jsBrowserDevelopmentRun
  ```

### Run Desktop (JVM) Application
```bash
.\gradlew.bat :composeApp:run
```

### Run Android Application
```bash
.\gradlew.bat :composeApp:assembleDebug
```

---

## Scheduler

APScheduler fires `_run_morning_briefs()` every day at **06:30 AM IST**.
Change timezone in `app/agent/scheduler.py` → `timezone="Your/Timezone"`.

The brief is stored in SQLite so the frontend app gets an **instant response** when it opens.

---

## Project Structure

```
backend/
├── main.py                    ← FastAPI app + lifespan
├── requirements.txt
├── .env.example
├── Dockerfile
└── app/
    ├── config.py              ← Pydantic settings (reads .env)
    ├── api/
    │   ├── onboarding.py      ← POST /api/onboarding
    │   ├── brief.py           ← GET  /api/brief/{user_id}
    │   ├── progress.py        ← GET  /api/workout, /api/meals, POST /api/feedback
    │   └── routes.py          ← GET  /api/progress/{user_id}
    ├── agent/
    │   ├── brain.py           ← Gemini function-calling loop
    │   ├── tools.py           ← analyze_trends, plan_workout, suggest_meals
    │   ├── scheduler.py       ← APScheduler 06:30am daily job
    │   └── prompts.py         ← System prompts + templates
    ├── services/
    │   ├── google_fit.py      ← Hybrid: mock + real Google Fit API
    │   ├── sleep.py           ← Hybrid: mock + real Oura API
    │   ├── nutrition.py       ← Hybrid: mock + real Cronometer API
    │   └── memory.py          ← Agent memory (SQLite-backed)
    ├── models/
    │   ├── user.py            ← UserProfile, UserFeedback
    │   ├── brief.py           ← DailyBrief, SleepData, StepsData, WorkoutPlan, MealPlan
    │   ├── workout.py         ← WorkoutRequest
    │   └── meal.py            ← MealRequest
    └── db/
        └── database.py        ← SQLite helpers (init, upsert, get)
```
