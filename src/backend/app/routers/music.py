"""
MoodBridge — /predict/music router
"""
import logging

import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException

from app.models_loader import get_music_artefacts
from app.schemas import MoodProbabilities, MusicMoodResponse, MusicRequest

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/predict", tags=["Music"])


@router.post("/music", response_model=MusicMoodResponse, summary="Predict music mood")
def predict_music(req: MusicRequest) -> MusicMoodResponse:
    """
    Predict the **mood** of a track from its Spotify audio features.

    Returns one of: **Happy · Energetic · Sad · Calm**
    """
    try:
        art           = get_music_artefacts()
        feature_names = art["feature_names"]

        # Build feature row from request fields
        row = {
    "valence":          req.valence,
    "energy":           req.energy,
    "danceability":     req.danceability,
    "acousticness":     req.acousticness,
    "instrumentalness": req.instrumentalness,
    "liveness":         req.liveness,
    "loudness":         req.loudness,
    "speechiness":      req.speechiness,
    "tempo":            req.tempo,
}

        X = pd.DataFrame([row])
        # Ensure columns match training order; fill any extras with 0
        for col in feature_names:
            if col not in X.columns:
                X[col] = 0
        X = X[feature_names].fillna(0).astype(np.float32)

        X_sc = art["scaler"].transform(X)

        pred_id   = int(art["obj"].predict(X_sc)[0])
        pred_prob = art["obj"].predict_proba(X_sc)[0]

        label_map = art["label_map"]
        mood      = label_map[pred_id]
        prob_dict = {label_map[i]: float(pred_prob[i]) for i in range(4)}

        return MusicMoodResponse(
            track_name=req.track_name,
            artist_name=req.artist_name,
            mood=mood,
            mood_id=pred_id,
            confidence=float(pred_prob[pred_id]),
            probabilities=MoodProbabilities(**prob_dict),
            model=art["meta"].get("best_model", "unknown"),
        )

    except Exception as exc:
        logger.exception("Music prediction failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
