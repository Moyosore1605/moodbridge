"""
MoodBridge — /predict/movie router
"""
import logging

import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException
from scipy.sparse import csr_matrix, hstack

from app.models_loader import get_movie_artefacts
from app.schemas import MovieMoodResponse, MovieRequest, MoodProbabilities

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/predict", tags=["Movie"])


def _build_feature_row(req: MovieRequest, art: dict) -> object:
    """Convert a MovieRequest into the scaled sparse feature vector."""
    top_langs      = art["top_languages"]
    numeric_feats  = art["numeric_features"]
    all_genre_names = art["all_genre_names"]

    # ── Language one-hot ───────────────────────────────────────────────────
    lang_clean = req.original_language if req.original_language in top_langs else "other"
    lang_cols  = {f"lang_{l}": 0 for l in top_langs + ["other"]}
    lang_cols[f"lang_{lang_clean}"] = 1

    # ── Genre binary features ──────────────────────────────────────────────
    film_genres = [g.strip() for g in req.genres.split(",") if g.strip()] \
                  if req.genres else []
    genre_cols = {
        f"genre_{g.replace(' ', '_')}": int(g in film_genres)
        for g in all_genre_names
    }

    # ── Assemble numeric row ───────────────────────────────────────────────
    row = {
        "vote_average": req.vote_average,
        "vote_count":   req.vote_count,
        "popularity":   req.popularity,
        "runtime":      req.runtime,
        "budget":       req.budget  if req.budget  > 0 else 0,
        "revenue":      req.revenue if req.revenue > 0 else 0,
        "release_year": req.release_year,
        **lang_cols,
        **genre_cols,
    }

    X_num = pd.DataFrame([row])
    for col in numeric_feats:
        if col not in X_num.columns:
            X_num[col] = 0
    X_num = X_num[numeric_feats].fillna(0).astype(np.float32)

    # ── TF-IDF text ────────────────────────────────────────────────────────
    tagline  = req.tagline or ""
    overview = req.overview or ""
    text     = tagline + " " + tagline + " " + overview   # tagline ×2 weight
    X_text   = art["tfidf"].transform([text])

    # ── Combine & scale ────────────────────────────────────────────────────
    X_combined = hstack([csr_matrix(X_num.values), X_text])
    return art["scaler"].transform(X_combined)


@router.post("/movie", response_model=MovieMoodResponse, summary="Predict movie mood")
def predict_movie(req: MovieRequest) -> MovieMoodResponse:
    """
    Predict the **mood** of a movie from its metadata and description.

    Returns one of: **Happy · Energetic · Sad · Calm**
    """
    try:
        art = get_movie_artefacts()
        X_sc = _build_feature_row(req, art)

        if art["is_ensemble"]:
            obj = art["obj"]
            w   = art["ensemble_weights"]
            avg = (
                w[0] * obj["lr"].predict_proba(X_sc)
              + w[1] * obj["svm"].predict_proba(X_sc)
              + w[2] * obj["xgb"].predict_proba(X_sc)
            ) / w.sum()
            pred_id   = int(np.argmax(avg[0]))
            pred_prob = avg[0]
        else:
            pred_id   = int(art["obj"].predict(X_sc)[0])
            pred_prob = art["obj"].predict_proba(X_sc)[0]

        label_map = art["label_map"]   # {0: "Happy", 1: "Energetic", …}
        mood      = label_map[pred_id]

        # Build ordered probability dict (keys always 0–3)
        prob_dict = {label_map[i]: float(pred_prob[i]) for i in range(4)}

        return MovieMoodResponse(
            title=req.title,
            mood=mood,
            mood_id=pred_id,
            confidence=float(pred_prob[pred_id]),
            probabilities=MoodProbabilities(**prob_dict),
            model=art["meta"]["best_model"],
        )

    except Exception as exc:
        logger.exception("Movie prediction failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
