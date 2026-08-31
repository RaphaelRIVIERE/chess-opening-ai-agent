"""Schémas Pydantic pour l'historique des ouvertures suivies par l'utilisateur (MongoDB)."""

from datetime import UTC, datetime

from pydantic import BaseModel, Field

from app.models.rag import VectorSearchResponse
from app.models.videos import VideosResponse


class OpeningStepBase(BaseModel):
    """Champs communs à une étape, qu'elle vienne du client ou soit déjà enregistrée."""

    fen: str
    move_san: str
    source: str
    opening_name: str | None = None
    context: VectorSearchResponse | None = None
    videos: VideosResponse | None = None


class OpeningStep(OpeningStepBase):
    """Une étape du suivi : le coup joué et ce que l'agent a trouvé à ce moment là."""

    recorded_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class TrackedOpening(BaseModel):
    """Une ouverture suivie par l'utilisateur, avec l'historique complet des étapes."""

    id: str
    name: str
    starting_fen: str
    steps: list[OpeningStep] = []
    created_at: datetime
    updated_at: datetime


class TrackedOpeningSummary(BaseModel):
    """Version allégée d'une ouverture suivie, pour l'affichage en liste."""

    id: str
    name: str
    starting_fen: str
    steps_count: int
    created_at: datetime
    updated_at: datetime


class CreateTrackedOpeningRequest(BaseModel):
    """Requête pour commencer le suivi d'une nouvelle ouverture."""

    starting_fen: str
    name: str | None = None


class AddOpeningStepRequest(OpeningStepBase):
    """Requête pour ajouter une étape à une ouverture déjà suivie."""
