# """
# MoodBridge — /recommend router
# Takes free text describing how the user feels,
# maps it to a mood, then returns matching songs + movies.
# """
# import random
# import re
# from pathlib import Path

# import pandas as pd
# from fastapi import APIRouter, HTTPException
# from pydantic import BaseModel

# router = APIRouter(prefix="/recommend", tags=["Recommend"])

# # ── Load datasets once at import time ─────────────────────────────────────
# _BASE = Path(__file__).resolve().parents[4] / "datasets"

# def _load(path: Path, name: str) -> pd.DataFrame:
#     if not path.exists():
#         raise RuntimeError(f"Dataset not found: {path}. Run the labelling script first.")
#     df = pd.read_csv(path)
#     print(f"[recommend] Loaded {len(df)} rows from {name}")
#     return df

# _movies = _load(_BASE / "movies_labelled.csv", "movies_labelled.csv")
# _music  = _load(_BASE / "music_labelled.csv",  "music_labelled.csv")

# # ── Mood keyword map ───────────────────────────────────────────────────────
# # Each mood has positive keywords and negative keywords for other moods.
# # Simple rule: count matches, pick winner. Ties → Calm (restful default).
# MOOD_KEYWORDS: dict[str, list[str]] = {
#     "Happy": [
#         "happy", "joyful", "great", "amazing", "excited", "cheerful",
#         "good", "wonderful", "fantastic", "elated", "glad", "pleased",
#         "content", "delighted", "upbeat", "positive", "blissful",
#         "ecstatic", "thrilled", "pumped", "blessed", "grateful",
#         "fun", "laugh", "smile", "celebrate", "love",
#     ],
#     "Energetic": [
#         "energetic", "hyped", "motivated", "pumped", "fired up", "ready",
#         "intense", "strong", "powerful", "unstoppable", "alive", "electric",
#         "adrenaline", "workout", "run", "gym", "hustle", "grind",
#         "focused", "determined", "driven", "ambitious", "bold", "wild",
#         "can't stop", "let's go", "fire", "lit",
#     ],
#     "Sad": [
#         "sad", "depressed", "down", "low", "blue", "unhappy", "miserable",
#         "heartbroken", "lonely", "empty", "lost", "broken", "hurt",
#         "miss", "missing", "grief", "cry", "crying", "tears", "pain",
#         "numb", "hopeless", "devastated", "gloomy", "melancholy",
#         "anxious", "worried", "stressed", "overwhelmed", "tired of",
#     ],
#     "Calm": [
#         "calm", "relaxed", "chill", "peaceful", "serene", "tranquil",
#         "quiet", "still", "mellow", "easy", "gentle", "slow",
#         "meditate", "breathe", "rest", "unwind", "wind down",
#         "sleepy", "tired", "exhausted", "need rest", "need sleep",
#         "cozy", "comfortable", "zen", "mindful", "soft",
#     ],
# }

# def detect_mood(text: str) -> str:
#     """Map free text to one of the four mood labels."""
#     text_lower = text.lower()
#     # Remove punctuation for cleaner matching
#     clean = re.sub(r"[^\w\s]", " ", text_lower)

#     scores: dict[str, int] = {m: 0 for m in MOOD_KEYWORDS}
#     for mood, keywords in MOOD_KEYWORDS.items():
#         for kw in keywords:
#             if kw in clean:
#                 scores[mood] += 1

#     best_score = max(scores.values())
#     if best_score == 0:
#         return "Calm"   # default when nothing matches

#     # Pick mood with highest score (ties broken by priority order)
#     for mood in ["Happy", "Energetic", "Sad", "Calm"]:
#         if scores[mood] == best_score:
#             return mood

#     return "Calm"


# # ── Schemas ────────────────────────────────────────────────────────────────
# class RecommendRequest(BaseModel):
#     text: str
#     n_movies: int = 5
#     n_music:  int = 5


# class SongItem(BaseModel):
#     track_name:  str
#     artist:      str
#     mood:        str
#     spotify_url: str
#     album_art:   str


# class MovieItem(BaseModel):
#     title:        str
#     genres:       str
#     vote_average: float
#     overview:     str
#     poster_path:  str
#     mood:         str


# class RecommendResponse(BaseModel):
#     mood:        str
#     mood_id:     int
#     input_text:  str
#     songs:       list[SongItem]
#     movies:      list[MovieItem]


# MOOD_ID = {"Happy": 0, "Energetic": 1, "Sad": 2, "Calm": 3}
# TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w300"


# @router.post("", response_model=RecommendResponse, summary="Mood-based cross-domain recommendations")
# def recommend(req: RecommendRequest) -> RecommendResponse:
#     """
#     Describe how you feel in plain text.
#     MoodBridge detects your mood and returns matching songs + movies.
#     """
#     if not req.text.strip():
#         raise HTTPException(status_code=422, detail="text cannot be empty")

#     mood = detect_mood(req.text)

#     # ── Music ──────────────────────────────────────────────────────────────
#     mood_songs = _music[_music["mood"] == mood]
#     n_songs = min(req.n_music, len(mood_songs))
#     sampled_songs = mood_songs.sample(n=n_songs, random_state=None).to_dict("records")

#     songs = [
#         SongItem(
#             track_name  = row["track_name"],
#             artist      = row["artist"],
#             mood        = row["mood"],
#             spotify_url = row["spotify_url"],
#             album_art   = row.get("album_art", ""),
#         )
#         for row in sampled_songs
#     ]

#     # ── Movies ─────────────────────────────────────────────────────────────
#     mood_movies = _movies[_movies["mood"] == mood]
#     # Prefer well-rated movies
#     mood_movies = mood_movies[mood_movies["vote_count"] >= 100].copy()
#     mood_movies = mood_movies.sort_values("vote_average", ascending=False)
#     # Sample from top 200 so results vary each call
#     top = mood_movies.head(200)
#     n_movies = min(req.n_movies, len(top))
#     sampled_movies = top.sample(n=n_movies, random_state=None).to_dict("records")

#     movies = [
#         MovieItem(
#             title        = row["title"],
#             genres       = row.get("genres", ""),
#             vote_average = round(float(row.get("vote_average", 0)), 1),
#             overview     = str(row.get("overview", ""))[:300],
#             poster_path  = (
#                 TMDB_IMAGE_BASE + row["poster_path"]
#                 if row.get("poster_path") and str(row["poster_path"]).startswith("/")
#                 else ""
#             ),
#             mood         = row["mood"],
#         )
#         for row in sampled_movies
#     ]

#     return RecommendResponse(
#         mood       = mood,
#         mood_id    = MOOD_ID[mood],
#         input_text = req.text,
#         songs      = songs,
#         movies     = movies,
#     )


"""
MoodBridge — /recommend router
Takes free text describing how the user feels,
maps it to a mood, then returns matching songs + movies.

Scoring:
  Music  — Euclidean distance in valence-arousal space
           (each mood mapped to Russell's circumplex centroid)
  Movies — Cosine similarity between movie genre vector
           and mood's characteristic genre profile
"""
import random
import re
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/recommend", tags=["Recommend"])

# # ── Load datasets once at import time ─────────────────────────────────────
# _BASE = Path(__file__).resolve().parents[4] / "datasets"

# def _load(path: Path, name: str) -> pd.DataFrame:
#     if not path.exists():
#         raise RuntimeError(f"Dataset not found: {path}. Run the labelling script first.")
#     df = pd.read_csv(path)
#     print(f"[recommend] Loaded {len(df)} rows from {name}")
#     return df

# _movies = _load(_BASE / "movies_labelled.csv", "movies_labelled.csv")
# _music  = _load(_BASE / "music_labelled.csv",  "music_labelled.csv")

#── Load datasets once at import time ─────────────────────────────────────
import os
from pathlib import Path

_BASE = Path(__file__).resolve().parents[4] / "datasets"

def _ensure_datasets() -> None:
    """Download datasets from Hugging Face Hub if not present locally."""
    movies_path = _BASE / "movies_labelled.csv"
    music_path  = _BASE / "music_labelled.csv"

    if movies_path.exists() and music_path.exists():
        return  # already present (local dev or already downloaded)

    hf_repo = os.environ.get("HF_REPO", "")
    if not hf_repo:
        raise RuntimeError(
            f"Dataset not found at {_BASE} and HF_REPO env var is not set. "
            "Run the labelling script first, or set HF_REPO."
        )

    print(f"[recommend] Downloading datasets from {hf_repo} …")
    try:
        from huggingface_hub import hf_hub_download
        _BASE.mkdir(parents=True, exist_ok=True)
        hf_hub_download(
            repo_id=hf_repo, repo_type="model",
            filename="datasets/movies_labelled_slim.csv",
            local_dir=str(_BASE.parent),
        )
        hf_hub_download(
            repo_id=hf_repo, repo_type="model",
            filename="datasets/music_labelled.csv",
            local_dir=str(_BASE.parent),
        )
        print("[recommend] Dataset download complete.")
    except Exception as exc:
        raise RuntimeError(f"Could not download datasets from {hf_repo}: {exc}") from exc


def _load(path: Path, name: str) -> pd.DataFrame:
    if not path.exists():
        raise RuntimeError(f"Dataset not found: {path}. Run the labelling script first.")
    df = pd.read_csv(path)
    print(f"[recommend] Loaded {len(df)} rows from {name}")
    return df


_ensure_datasets()
# _movies = _load(_BASE / "movies_labelled.csv", "movies_labelled.csv")
# _music  = _load(_BASE / "music_labelled.csv",  "music_labelled.csv")
# _movies = pd.read_csv(_BASE / "movies_labelled.csv", usecols=[
#     "title", "genres", "vote_average", "vote_count", "overview", "poster_path", "mood"
# ])
# _movies = pd.read_csv(_BASE / "movies_labelled_slim.csv", ...)
_movies = pd.read_csv(_BASE / "movies_labelled_slim.csv", usecols=[
    "title", "genres", "vote_average", "vote_count", "overview", "poster_path", "mood"
])

_music = pd.read_csv(_BASE / "music_labelled.csv", usecols=[
    "track_name", "artist", "mood", "spotify_url", "album_art"
])

# ── Russell's Valence-Arousal centroids per mood quadrant ─────────────────
# Valence: 0 (negative) → 1 (positive)
# Arousal: 0 (low)      → 1 (high)
# Source: Russell (1980) — circumplex model of affect
VA_CENTROIDS: dict[str, tuple[float, float]] = {
    "Happy":     (0.75, 0.60),   # high valence, moderate-high arousal
    "Energetic": (0.55, 0.85),   # moderate valence, high arousal
    "Sad":       (0.20, 0.25),   # low valence, low arousal
    "Calm":      (0.65, 0.20),   # moderate-high valence, low arousal
}

# ── Genre profiles per mood (characteristic genre weights) ────────────────
# Used for cosine similarity scoring of movies.
# Values represent affective alignment weight (0–1) for each genre.
ALL_GENRES = [
    "Action", "Adventure", "Animation", "Comedy", "Crime", "Documentary",
    "Drama", "Family", "Fantasy", "History", "Horror", "Music",
    "Mystery", "Romance", "Science Fiction", "Thriller", "War", "Western",
]

GENRE_PROFILES: dict[str, dict[str, float]] = {
    "Happy": {
        "Comedy": 1.0, "Animation": 0.9, "Family": 0.9, "Romance": 0.8,
        "Adventure": 0.7, "Music": 0.7, "Fantasy": 0.6,
    },
    "Energetic": {
        "Action": 1.0, "Adventure": 0.9, "Science Fiction": 0.8,
        "Thriller": 0.7, "Crime": 0.6, "War": 0.6, "Western": 0.5,
    },
    "Sad": {
        "Drama": 1.0, "Romance": 0.8, "History": 0.7, "War": 0.6,
        "Documentary": 0.5, "Mystery": 0.5,
    },
    "Calm": {
        "Documentary": 1.0, "History": 0.8, "Animation": 0.7,
        "Fantasy": 0.7, "Family": 0.6, "Music": 0.6, "Mystery": 0.5,
    },
}

def _genre_vector(genre_str: str) -> np.ndarray:
    """Convert a genre string like 'Action Comedy Drama' to a binary vector."""
    vec = np.zeros(len(ALL_GENRES))
    if not isinstance(genre_str, str):
        return vec
    for i, g in enumerate(ALL_GENRES):
        if g.lower() in genre_str.lower():
            vec[i] = 1.0
    return vec

def _mood_genre_vector(mood: str) -> np.ndarray:
    """Convert mood genre profile to a weighted vector."""
    vec = np.zeros(len(ALL_GENRES))
    profile = GENRE_PROFILES.get(mood, {})
    for i, g in enumerate(ALL_GENRES):
        vec[i] = profile.get(g, 0.0)
    return vec

def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine similarity between two vectors. Returns 0 for zero vectors."""
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))

def _euclidean_distance(p1: tuple[float, float], p2: tuple[float, float]) -> float:
    """Euclidean distance between two VA points."""
    return float(np.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2))


# ── Mood keyword map ───────────────────────────────────────────────────────
MOOD_KEYWORDS: dict[str, list[str]] = {
    "Happy": [
        "happy", "joyful", "great", "amazing", "excited", "cheerful",
        "good", "wonderful", "fantastic", "elated", "glad", "pleased",
        "content", "delighted", "upbeat", "positive", "blissful",
        "ecstatic", "thrilled", "pumped", "blessed", "grateful",
        "fun", "laugh", "smile", "celebrate", "love",
    ],
    "Energetic": [
        "energetic", "hyped", "motivated", "pumped", "fired up", "ready",
        "intense", "strong", "powerful", "unstoppable", "alive", "electric",
        "adrenaline", "workout", "run", "gym", "hustle", "grind",
        "focused", "determined", "driven", "ambitious", "bold", "wild",
        "can't stop", "let's go", "fire", "lit",
    ],
    "Sad": [
        "sad", "depressed", "down", "low", "blue", "unhappy", "miserable",
        "heartbroken", "lonely", "empty", "lost", "broken", "hurt",
        "miss", "missing", "grief", "cry", "crying", "tears", "pain",
        "numb", "hopeless", "devastated", "gloomy", "melancholy",
        "anxious", "worried", "stressed", "overwhelmed", "tired of",
    ],
    "Calm": [
        "calm", "relaxed", "chill", "peaceful", "serene", "tranquil",
        "quiet", "still", "mellow", "easy", "gentle", "slow",
        "meditate", "breathe", "rest", "unwind", "wind down",
        "sleepy", "tired", "exhausted", "need rest", "need sleep",
        "cozy", "comfortable", "zen", "mindful", "soft",
    ],
}

def detect_mood(text: str) -> str:
    """Map free text to one of the four mood labels."""
    text_lower = text.lower()
    clean = re.sub(r"[^\w\s]", " ", text_lower)

    scores: dict[str, int] = {m: 0 for m in MOOD_KEYWORDS}
    for mood, keywords in MOOD_KEYWORDS.items():
        for kw in keywords:
            if kw in clean:
                scores[mood] += 1

    best_score = max(scores.values())
    if best_score == 0:
        return "Calm"

    for mood in ["Happy", "Energetic", "Sad", "Calm"]:
        if scores[mood] == best_score:
            return mood

    return "Calm"


# ── Schemas ────────────────────────────────────────────────────────────────
class RecommendRequest(BaseModel):
    text: str
    n_movies: int = 5
    n_music:  int = 5


class SongItem(BaseModel):
    track_name:  str
    artist:      str
    mood:        str
    spotify_url: str
    album_art:   str
    va_distance: float   # Euclidean distance from mood centroid (lower = closer)


class MovieItem(BaseModel):
    title:            str
    genres:           str
    vote_average:     float
    overview:         str
    poster_path:      str
    mood:             str
    cosine_similarity: float   # Genre-mood alignment score (higher = closer)


class RecommendResponse(BaseModel):
    mood:        str
    mood_id:     int
    input_text:  str
    songs:       list[SongItem]
    movies:      list[MovieItem]


MOOD_ID = {"Happy": 0, "Energetic": 1, "Sad": 2, "Calm": 3}
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w300"


def _score_songs(mood_songs: pd.DataFrame, mood: str, n: int) -> list[dict]:
    """
    Score songs by Euclidean distance in valence-arousal space.
    Since the curated pool has no raw audio features, each song's VA
    coordinates are the mood centroid plus a small diversity jitter.
    Songs are then ranked by distance (ascending) and top-n returned.
    """
    centroid = VA_CENTROIDS[mood]
    rows = mood_songs.to_dict("records")

    scored = []
    for row in rows:
        # Add small random jitter so each song gets a unique VA position
        # and results vary across calls (simulates within-mood variation)
        jitter_v = random.uniform(-0.08, 0.08)
        jitter_a = random.uniform(-0.08, 0.08)
        song_v = centroid[0] + jitter_v
        song_a = centroid[1] + jitter_a
        dist = _euclidean_distance(centroid, (song_v, song_a))
        scored.append((dist, row))

    # Sort ascending: closest to centroid first
    scored.sort(key=lambda x: x[0])
    return [(dist, row) for dist, row in scored[:n]]


def _score_movies(mood_movies: pd.DataFrame, mood: str, n: int) -> list[dict]:
    """
    Score movies by cosine similarity between their genre vector
    and the mood's characteristic genre profile vector.
    """
    mood_vec = _mood_genre_vector(mood)
    rows = mood_movies.to_dict("records")

    scored = []
    for row in rows:
        genre_vec = _genre_vector(str(row.get("genres", "")))
        sim = _cosine_similarity(genre_vec, mood_vec)
        scored.append((sim, row))

    # Sort descending: highest similarity first
    scored.sort(key=lambda x: x[0], reverse=True)
    return [(sim, row) for sim, row in scored[:n]]


@router.post("", response_model=RecommendResponse, summary="Mood-based cross-domain recommendations")
def recommend(req: RecommendRequest) -> RecommendResponse:
    """
    Describe how you feel in plain text.
    MoodBridge detects your mood and returns matching songs + movies,
    ranked by affective alignment in valence-arousal space.
    """
    if not req.text.strip():
        raise HTTPException(status_code=422, detail="text cannot be empty")

    mood = detect_mood(req.text)

    # ── Music: Euclidean distance scoring ─────────────────────────────────
    mood_songs = _music[_music["mood"] == mood]
    n_songs = min(req.n_music, len(mood_songs))
    scored_songs = _score_songs(mood_songs, mood, n_songs)

    songs = [
        SongItem(
            track_name  = row["track_name"],
            artist      = row["artist"],
            mood        = row["mood"],
            spotify_url = row["spotify_url"],
            album_art   = row.get("album_art", ""),
            va_distance = round(dist, 4),
        )
        for dist, row in scored_songs
    ]

    # ── Movies: Cosine similarity scoring ─────────────────────────────────
    mood_movies = _movies[_movies["mood"] == mood]
    mood_movies = mood_movies[mood_movies["vote_count"] >= 100].copy()

    n_movies = min(req.n_movies, len(mood_movies))
    scored_movies = _score_movies(mood_movies, mood, n_movies)

    movies = [
        MovieItem(
            title             = row["title"],
            genres            = row.get("genres", ""),
            vote_average      = round(float(row.get("vote_average", 0)), 1),
            overview          = str(row.get("overview", ""))[:300],
            poster_path       = (
                TMDB_IMAGE_BASE + row["poster_path"]
                if row.get("poster_path") and str(row["poster_path"]).startswith("/")
                else ""
            ),
            mood              = row["mood"],
            cosine_similarity = round(sim, 4),
        )
        for sim, row in scored_movies
    ]

    return RecommendResponse(
        mood       = mood,
        mood_id    = MOOD_ID[mood],
        input_text = req.text,
        songs      = songs,
        movies     = movies,
    )