import sqlite3
from contextlib import contextmanager
from pathlib import Path
import json
from datetime import datetime


DB_PATH = Path("fitbrain.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Create all tables on startup."""
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id     TEXT PRIMARY KEY,
                name        TEXT NOT NULL,
                age         INTEGER,
                weight_kg   REAL,
                height_cm   REAL,
                goal        TEXT,
                activity_level TEXT DEFAULT 'moderate',
                dietary_preferences TEXT DEFAULT '[]',
                google_fit_connected INTEGER DEFAULT 0,
                sleep_tracker_connected INTEGER DEFAULT 0,
                nutrition_connected INTEGER DEFAULT 0,
                google_access_token TEXT,
                created_at  TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS daily_health (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id         TEXT NOT NULL,
                date            TEXT NOT NULL,
                steps           INTEGER,
                calories_burned INTEGER,
                active_minutes  INTEGER,
                heart_rate_avg  INTEGER,
                sleep_hours     REAL,
                sleep_quality   INTEGER,
                deep_sleep_hours REAL,
                calories_consumed INTEGER,
                protein_g       REAL,
                carbs_g         REAL,
                fat_g           REAL,
                hrv_score       INTEGER,
                recovery_score  INTEGER,
                source          TEXT DEFAULT 'mock',
                created_at      TEXT DEFAULT (datetime('now')),
                UNIQUE(user_id, date)
            );

            CREATE TABLE IF NOT EXISTS daily_briefs (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     TEXT NOT NULL,
                date        TEXT NOT NULL,
                brief_json  TEXT NOT NULL,
                created_at  TEXT DEFAULT (datetime('now')),
                UNIQUE(user_id, date)
            );

            CREATE TABLE IF NOT EXISTS feedback (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     TEXT NOT NULL,
                rating      INTEGER,
                comment     TEXT,
                brief_date  TEXT,
                created_at  TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS agent_memory (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     TEXT NOT NULL,
                memory_key  TEXT NOT NULL,
                memory_value TEXT NOT NULL,
                updated_at  TEXT DEFAULT (datetime('now')),
                UNIQUE(user_id, memory_key)
            );
        """)


# ── helper utilities ─────────────────────────────────────────────────────────

def upsert_user(user_data: dict) -> None:
    with get_db() as conn:
        conn.execute("""
            INSERT INTO users
                (user_id, name, age, weight_kg, height_cm, goal,
                 activity_level, dietary_preferences,
                 google_fit_connected, sleep_tracker_connected, nutrition_connected)
            VALUES
                (:user_id, :name, :age, :weight_kg, :height_cm, :goal,
                 :activity_level, :dietary_preferences,
                 :google_fit_connected, :sleep_tracker_connected, :nutrition_connected)
            ON CONFLICT(user_id) DO UPDATE SET
                name = excluded.name,
                age = excluded.age,
                weight_kg = excluded.weight_kg,
                height_cm = excluded.height_cm,
                goal = excluded.goal,
                activity_level = excluded.activity_level,
                dietary_preferences = excluded.dietary_preferences,
                google_fit_connected = excluded.google_fit_connected,
                sleep_tracker_connected = excluded.sleep_tracker_connected,
                nutrition_connected = excluded.nutrition_connected
        """, user_data)


def get_user(user_id: str) -> dict | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        return dict(row) if row else None


def upsert_daily_health(data: dict) -> None:
    with get_db() as conn:
        conn.execute("""
            INSERT INTO daily_health
                (user_id, date, steps, calories_burned, active_minutes,
                 heart_rate_avg, sleep_hours, sleep_quality, deep_sleep_hours,
                 calories_consumed, protein_g, carbs_g, fat_g, hrv_score, recovery_score, source)
            VALUES
                (:user_id, :date, :steps, :calories_burned, :active_minutes,
                 :heart_rate_avg, :sleep_hours, :sleep_quality, :deep_sleep_hours,
                 :calories_consumed, :protein_g, :carbs_g, :fat_g, :hrv_score, :recovery_score, :source)
            ON CONFLICT(user_id, date) DO UPDATE SET
                steps = excluded.steps,
                calories_burned = excluded.calories_burned,
                active_minutes = excluded.active_minutes,
                heart_rate_avg = excluded.heart_rate_avg,
                sleep_hours = excluded.sleep_hours,
                sleep_quality = excluded.sleep_quality,
                deep_sleep_hours = excluded.deep_sleep_hours,
                calories_consumed = excluded.calories_consumed,
                protein_g = excluded.protein_g,
                carbs_g = excluded.carbs_g,
                fat_g = excluded.fat_g,
                hrv_score = excluded.hrv_score,
                recovery_score = excluded.recovery_score,
                source = excluded.source
        """, data)


def get_health_history(user_id: str, days: int = 7) -> list[dict]:
    with get_db() as conn:
        rows = conn.execute("""
            SELECT * FROM daily_health
            WHERE user_id = ?
            ORDER BY date DESC
            LIMIT ?
        """, (user_id, days)).fetchall()
        return [dict(r) for r in rows]


def save_brief(user_id: str, date: str, brief_json: str) -> None:
    with get_db() as conn:
        conn.execute("""
            INSERT INTO daily_briefs (user_id, date, brief_json)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, date) DO UPDATE SET
                brief_json = excluded.brief_json,
                created_at = datetime('now')
        """, (user_id, date, brief_json))


def get_brief(user_id: str, date: str) -> str | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT brief_json FROM daily_briefs WHERE user_id = ? AND date = ?",
            (user_id, date)
        ).fetchone()
        return row["brief_json"] if row else None


def save_feedback(user_id: str, rating: int, comment: str | None, brief_date: str | None) -> None:
    with get_db() as conn:
        conn.execute("""
            INSERT INTO feedback (user_id, rating, comment, brief_date)
            VALUES (?, ?, ?, ?)
        """, (user_id, rating, comment, brief_date))


def set_memory(user_id: str, key: str, value: str) -> None:
    with get_db() as conn:
        conn.execute("""
            INSERT INTO agent_memory (user_id, memory_key, memory_value)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, memory_key) DO UPDATE SET
                memory_value = excluded.memory_value,
                updated_at = datetime('now')
        """, (user_id, key, value))


def get_memory(user_id: str, key: str) -> str | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT memory_value FROM agent_memory WHERE user_id = ? AND memory_key = ?",
            (user_id, key)
        ).fetchone()
        return row["memory_value"] if row else None


def get_all_user_ids() -> list[str]:
    with get_db() as conn:
        rows = conn.execute("SELECT user_id FROM users").fetchall()
        return [r["user_id"] for r in rows]
