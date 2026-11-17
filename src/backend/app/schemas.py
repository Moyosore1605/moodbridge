"""
MoodBridge — Pydantic request / response schemas
"""
from typing import Literal
from pydantic import BaseModel, Field


# ── Shared response ────────────────────────────────────────────────────────

MoodLabel = Literal["Happy", "Energetic", "Sad", "Calm"]

class MoodProbabilities(BaseModel):
    Happy:    float = Field(..., ge=0, le=1)
    Energetic: float = Field(..., ge=0, le=1)
    Sad:      float = Field(..., ge=0, le=1)
    Calm:     float = Field(..., ge=0, le=1)

class MoodResponse(BaseModel):
    mood:          MoodLabel
    mood_id:       int           = Field(..., description="0=Happy 1=Energetic 2=Sad 3=Calm")
    confidence:    float         = Field(..., ge=0, le=1)
    probabilities: MoodProbabilities
    model:         str           = Field(..., description="Which model produced this prediction")


# ── Movie ──────────────────────────────────────────────────────────────────

class MovieRequest(BaseModel):
    title:             str   = Field(..., min_length=1, example="Inception")
    overview:          str   = Field("", example="A thief who steals corporate secrets …")
    tagline:           str   = Field("", example="Your mind is the scene of the crime.")
    genres:            str   = Field("", example="Action, Science Fiction, Thriller",
                                     description="Comma-separated genre list")
    vote_average:      float = Field(0.0, ge=0, le=10)
    vote_count:        int   = Field(0, ge=0)
    popularity:        float = Field(0.0, ge=0)
    runtime:           int   = Field(0, ge=0, description="Minutes")
    budget:            int   = Field(0, ge=0)
    revenue:           int   = Field(0, ge=0)
    release_year:      int   = Field(2000, ge=1900, le=2100)
    original_language: str   = Field("en", example="en")


class MovieMoodResponse(MoodResponse):
    title: str


# ── Music ──────────────────────────────────────────────────────────────────

class MusicRequest(BaseModel):
    """
    Audio features for a single track — mirrors the Spotify/TMDB audio-features schema.
    All float fields are 0-1 unless noted.
    """
    track_name:       str   = Field("", example="Blinding Lights")
    artist_name:      str   = Field("", example="The Weeknd")
    danceability:     float = Field(..., ge=0, le=1,   example=0.514)
    energy:           float = Field(..., ge=0, le=1,   example=0.730)
    loudness:         float = Field(...,                example=-5.934,
                                    description="dB, typically -60 to 0")
    speechiness:      float = Field(..., ge=0, le=1,   example=0.0539)
    acousticness:     float = Field(..., ge=0, le=1,   example=0.00146)
    instrumentalness: float = Field(..., ge=0, le=1,   example=0.0)
    liveness:         float = Field(..., ge=0, le=1,   example=0.0983)
    valence:          float = Field(..., ge=0, le=1,   example=0.334)
    tempo:            float = Field(...,                example=171.005,
                                    description="BPM")
    # duration_ms:      int   = Field(0, ge=0,            example=200040)
    # key:              int   = Field(0, ge=0, le=11,     example=6)
    # mode:             int   = Field(1, ge=0, le=1,      example=1,
    #                                 description="0=minor 1=major")
    # time_signature:   int   = Field(4, ge=1, le=7,      example=4)
    # popularity:       float = Field(0.0, ge=0, le=100,  example=87.0)


class MusicMoodResponse(MoodResponse):
    track_name:  str
    artist_name: str


# ── Cross-domain (the MoodBridge core endpoint) ────────────────────────────

class CrossDomainRequest(BaseModel):
    """
    Given a mood label (from either classifier), return the mood for use
    in the other domain's recommender.
    """
    mood:   MoodLabel
    domain: Literal["music", "movie"]   = Field(
        ..., description="Domain the mood came FROM"
    )


class CrossDomainResponse(BaseModel):
    source_mood:    MoodLabel
    source_domain:  str
    target_mood:    MoodLabel
    target_domain:  str
    description:    str


# ── Health ─────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status:        str
    movie_model:   str
    music_model:   str
    version:       str
