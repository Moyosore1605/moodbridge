"""
MoodBridge — centralised configuration
Reads from environment variables (set in .env or shell).
"""
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── Model paths ────────────────────────────────────────────────────────
    # On Render: models are downloaded to /opt/render/project/src/models
    # Locally:   relative path ../../models works from src/backend/app/
    # Override by setting MODELS_DIR env var on Render.
    MODELS_DIR: Path = Path("models")

    # Movie model artefacts
    @property
    def MOVIE_MODEL_PATH(self) -> Path:
        return self.MODELS_DIR / "movie_best_model.joblib"

    @property
    def MOVIE_SCALER_PATH(self) -> Path:
        return self.MODELS_DIR / "movie_scaler.joblib"

    @property
    def MOVIE_TFIDF_PATH(self) -> Path:
        return self.MODELS_DIR / "movie_tfidf.joblib"

    @property
    def MOVIE_META_PATH(self) -> Path:
        return self.MODELS_DIR / "movie_model_meta.json"

    # Music model artefacts
    @property
    def MUSIC_MODEL_PATH(self) -> Path:
        return self.MODELS_DIR / "music_best_model.joblib"

    @property
    def MUSIC_SCALER_PATH(self) -> Path:
        return self.MODELS_DIR / "music_scaler.joblib"

    @property
    def MUSIC_META_PATH(self) -> Path:
        return self.MODELS_DIR / "music_model_meta.json"

    # ── Spotify API ────────────────────────────────────────────────────────
    SPOTIFY_CLIENT_ID:     str = ""
    SPOTIFY_CLIENT_SECRET: str = ""

    # ── Hugging Face (for model download on Render) ────────────────────────
    HF_REPO: str = ""   # e.g. "yourname/moodbridge-models"

    # ── API settings ───────────────────────────────────────────────────────
    APP_NAME:    str = "MoodBridge API"
    APP_VERSION: str = "1.0.0"
    DEBUG:       bool = False
    HOST:        str = "0.0.0.0"
    PORT:        int = 8000

    # ── CORS ───────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: list[str] = ["*"]   # lock down in production


settings = Settings()
