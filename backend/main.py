"""
ASVS — Autonomous Startup Venture Studio
FastAPI application entry point.
"""

import logging
import os
import warnings
from contextlib import asynccontextmanager

# Suppress Google auth noise when langchain-google-genai is installed but not active
warnings.filterwarnings("ignore", message=".*default credentials.*", category=UserWarning)
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "asvs-local")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

from memory.long_term import init_db
from api.routes.sessions import router as sessions_router
from api.routes.analysis import router as analysis_router
from api.routes.scenarios import router as scenarios_router
from api.routes.reports import router as reports_router

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("ASVS starting up...")
    await init_db()
    os.makedirs("./pitch_decks", exist_ok=True)
    logger.info("Database initialized")
    yield
    logger.info("ASVS shutting down...")


app = FastAPI(
    title="Autonomous Startup Venture Studio (ASVS)",
    description="Multi-agent AI boardroom for startup evaluation",
    version="1.0.0",
    lifespan=lifespan,
)

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis_router)
app.include_router(sessions_router)
app.include_router(scenarios_router)
app.include_router(reports_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "ASVS"}


@app.get("/")
async def root():
    return {
        "service": "Autonomous Startup Venture Studio",
        "version": "1.0.0",
        "docs": "/docs",
    }
