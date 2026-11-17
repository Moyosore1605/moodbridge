"""
MoodBridge — model loader
Loads all ML artefacts once at startup and holds them in module-level singletons.
On Render (or any host without local models), downloads from Hugging Face Hub first.
"""
import json
import logging
import os
from pathlib import Path

import joblib
import numpy as np

from app.config import settings

logger = logging.getLogger(__name__)

# ── Singletons (populated by load_all_models) ──────────────────────────────
_movie_artefacts: dict | None = None
_music_artefacts: dict | None = None


def _ensure_models_downloaded() -> None:
    """
    If the models directory doesn't exist or is empty, download from Hugging Face Hub.
    Set HF_REPO env var to your repo, e.g. "yourname/moodbridge-models".
    """
    hf_repo = os.environ.get("HF_REPO", "")
    if not hf_repo:
        logger.info("HF_REPO not set — assuming models are present locally.")
        return

    models_dir = settings.MODELS_DIR
    # Check if the key model file already exists (skip download if it does)
    if (models_dir / "movie_best_model.joblib").exists():
        logger.info("Models already present at %s — skipping download.", models_dir)
        return

    logger.info("Downloading models from Hugging Face Hub: %s → %s", hf_repo, models_dir)
    try:
        from huggingface_hub import snapshot_download
        snapshot_download(
            repo_id=hf_repo,
            repo_type="model",
            local_dir=str(models_dir),
            ignore_patterns=[
                "*.md", ".gitattributes",
                "music_rf.joblib", "movie_rf.joblib",
                "movie_ens_svm.joblib", "movie_ens_lr.joblib",
                "movie_lr.joblib", "movie_svm.joblib",
                "music_svm.joblib", "movie_xgb.joblib",
                "music_xgb.joblib", "movie_ens_xgb.joblib",
                "scaler.joblib",
                "datasets/*",
            ],
        )
        logger.info("Model download complete.")
    except Exception as exc:
        logger.error("Failed to download models from HF Hub: %s", exc)
        raise RuntimeError(
            f"Could not download models from {hf_repo}. "
            "Check HF_REPO env var and network access."
        ) from exc


def _load_movie() -> dict:
    logger.info("Loading movie model artefacts …")
    meta = json.loads(settings.MOVIE_META_PATH.read_text())

    obj    = joblib.load(settings.MOVIE_MODEL_PATH)
    scaler = joblib.load(settings.MOVIE_SCALER_PATH)
    tfidf  = joblib.load(settings.MOVIE_TFIDF_PATH)

    is_ensemble = meta.get("best_model_type") == "ensemble"

    logger.info(
        "Movie model loaded: %s (ensemble=%s)  acc=%.4f",
        meta["best_model"],
        is_ensemble,
        meta.get("best_acc", 0),
    )
    return {
        "obj": obj,
        "scaler": scaler,
        "tfidf": tfidf,
        "meta": meta,
        "is_ensemble": is_ensemble,
        "label_map": {int(k): v for k, v in meta["label_map"].items()},
        "top_languages": meta["top_languages"],
        "numeric_features": meta["numeric_features"],
        "all_genre_names": meta.get("all_genre_names", []),
        "ensemble_weights": np.array(meta["ensemble_weights"])
            if meta.get("ensemble_weights") else None,
    }


def _load_music() -> dict:
    logger.info("Loading music model artefacts …")
    meta   = json.loads(settings.MUSIC_META_PATH.read_text())
    obj    = joblib.load(settings.MUSIC_MODEL_PATH)
    scaler = joblib.load(settings.MUSIC_SCALER_PATH)

    logger.info(
        "Music model loaded: %s  acc=%.4f",
        meta.get("best_model", "unknown"),
        meta.get("best_acc", meta.get("best_f1w", 0)),
    )
    return {
        "obj": obj,
        "scaler": scaler,
        "meta": meta,
        "label_map": {int(k): v for k, v in meta["label_map"].items()},
        "feature_names": meta.get("feature_names", meta.get("numeric_features", [])),
    }


def load_all_models() -> None:
    """Called once from the FastAPI lifespan hook."""
    global _movie_artefacts, _music_artefacts
    _ensure_models_downloaded()
    _movie_artefacts = _load_movie()
    _music_artefacts = _load_music()
    logger.info("All models ready.")


def get_movie_artefacts() -> dict:
    if _movie_artefacts is None:
        raise RuntimeError("Movie model not loaded. Call load_all_models() first.")
    return _movie_artefacts


def get_music_artefacts() -> dict:
    if _music_artefacts is None:
        raise RuntimeError("Music model not loaded. Call load_all_models() first.")
    return _music_artefacts
