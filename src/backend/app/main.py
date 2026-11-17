"""
MoodBridge API — main entry point
Run: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.config import settings
from app.models_loader import get_movie_artefacts, get_music_artefacts, load_all_models
from app.routers import bridge, movie, music
from app.routers.recommend import router as recommend_router
from app.schemas import HealthResponse

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("MoodBridge API starting up …")
    load_all_models()
    yield
    logger.info("MoodBridge API shutting down.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Cross-domain mood-aware recommender system.  \n"
        "Tell MoodBridge how you feel → get matching music + movies."
    ),
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recommend_router)
app.include_router(movie.router)
app.include_router(music.router)
app.include_router(bridge.router)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health() -> HealthResponse:
    movie_art = get_movie_artefacts()
    music_art = get_music_artefacts()
    return HealthResponse(
        status="ok",
        movie_model=movie_art["meta"]["best_model"],
        music_model=music_art["meta"].get("best_model", "unknown"),
        version=settings.APP_VERSION,
    )
