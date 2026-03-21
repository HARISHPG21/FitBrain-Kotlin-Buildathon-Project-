"""
APScheduler — runs the FitBrain agent for ALL users every day at 6:30 AM.
Results are pre-stored in SQLite so the app gets instant responses on open.
"""
import asyncio
import logging
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.db.database import get_all_user_ids
from app.agent.brain import run_agent

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler(timezone="Asia/Kolkata")  # IST — change to your TZ


def _run_morning_briefs():
    """Synchronous wrapper — APScheduler runs this in a thread."""
    user_ids = get_all_user_ids()
    if not user_ids:
        logger.info("Scheduler: no users found, skipping.")
        return

    logger.info(
        "Scheduler: generating morning briefs for %d user(s) at %s",
        len(user_ids),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    async def _run_all():
        for uid in user_ids:
            try:
                brief = await run_agent(uid)
                logger.info("Brief generated for user %s — recovery: %s", uid, brief.get("recovery_score"))
            except Exception as e:
                logger.error("Failed to generate brief for user %s: %s", uid, e)

    try:
        loop.run_until_complete(_run_all())
    finally:
        loop.close()


def start_scheduler():
    """Register the job and start the scheduler. Called once on app startup."""
    scheduler.add_job(
        _run_morning_briefs,
        trigger=CronTrigger(hour=6, minute=30),
        id="morning_brief",
        name="FitBrain Morning Brief Generator",
        replace_existing=True,
        misfire_grace_time=300,  # allow 5-minute window if server was briefly down
    )
    scheduler.start()
    logger.info("Scheduler started — morning briefs will run at 06:30 daily.")


def stop_scheduler():
    """Gracefully shut down scheduler on app teardown."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped.")
