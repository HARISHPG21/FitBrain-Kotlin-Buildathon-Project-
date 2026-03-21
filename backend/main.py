"""
FitBrain Backend — FastAPI entry point.
Run: uvicorn main:app --reload --port 8000
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import init_db
from app.agent.scheduler import start_scheduler, stop_scheduler
from app.api.onboarding import router as onboarding_router
from app.api.brief import router as brief_router
from app.api.progress import router as progress_router
from app.api.routes import router as routes_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)
logger = logging.getLogger("fitbrain")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("FitBrain backend starting up…")
    init_db()
    start_scheduler()
    yield
    stop_scheduler()
    logger.info("FitBrain backend shut down.")


app = FastAPI(
    title="FitBrain API",
    description=(
        "Your personal health OS — an AI agent that analyses sleep, activity, "
        "and nutrition data to deliver a personalised daily brief every morning."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Allow Android emulator (10.0.2.2) and local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ──────────────────────────────────────────────────────────
app.include_router(onboarding_router, prefix="/api", tags=["Onboarding"])
app.include_router(brief_router,      prefix="/api", tags=["Daily Brief"])
app.include_router(progress_router,   prefix="/api", tags=["Progress"])
app.include_router(routes_router,     prefix="/api", tags=["Workout & Meals & Feedback"])


@app.get("/", tags=["Health"])
async def root():
    return {
        "service": "FitBrain API",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}
