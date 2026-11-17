"""
MoodBridge — /bridge router
The cross-domain core: maps a mood from one domain into the other.
"""
from fastapi import APIRouter

from app.schemas import CrossDomainRequest, CrossDomainResponse

router = APIRouter(prefix="/bridge", tags=["MoodBridge"])

# Russell's Valence-Arousal quadrant descriptions
MOOD_DESCRIPTIONS: dict[str, str] = {
    "Happy":    "High valence · Low-medium arousal — feel-good, uplifting, joyful",
    "Energetic":"High arousal · Neutral valence — intense, fast-paced, adrenaline-driven",
    "Sad":      "Low valence · Low arousal — melancholic, heavy, emotionally weighted",
    "Calm":     "Low arousal · Neutral/positive valence — peaceful, slow, contemplative",
}

# Cross-domain mood map
# Mood is universal across domains — Happy music → Happy movie and vice versa.
# The mapping is 1-to-1 (same Russell quadrant in both domains).
CROSS_DOMAIN_MAP: dict[str, str] = {
    "Happy":    "Happy",
    "Energetic":"Energetic",
    "Sad":      "Sad",
    "Calm":     "Calm",
}

DOMAIN_LABELS = {"music": "Music", "movie": "Movie"}


@router.post(
    "/recommend",
    response_model=CrossDomainResponse,
    summary="Cross-domain mood bridge",
)
def cross_domain_bridge(req: CrossDomainRequest) -> CrossDomainResponse:
    """
    Given a **mood** detected in one domain (music or movie),
    return the equivalent mood to use for recommendations in the other domain.

    This is the core MoodBridge primitive — the recommender layer calls this
    to translate a detected music mood into a movie filter and vice versa.
    """
    target_domain = "movie" if req.domain == "music" else "music"
    target_mood   = CROSS_DOMAIN_MAP[req.mood]

    return CrossDomainResponse(
        source_mood=req.mood,
        source_domain=DOMAIN_LABELS[req.domain],
        target_mood=target_mood,
        target_domain=DOMAIN_LABELS[target_domain],
        description=MOOD_DESCRIPTIONS[target_mood],
    )
