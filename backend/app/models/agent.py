"""Schéma de la réponse combinée de l'agent (résultat du graphe LangGraph)."""

from pydantic import BaseModel

from app.models.evaluation import EvaluationResponse
from app.models.moves import MovesResponse
from app.models.rag import VectorSearchResponse
from app.models.videos import VideosResponse


class AnalyzeResponse(BaseModel):
    """Résultat complet d'une analyse : source utilisée, coups ou évaluation,
    contexte Wikichess et vidéos YouTube."""

    fen: str
    source: str
    moves: MovesResponse | None = None
    evaluation: EvaluationResponse | None = None
    opening_name: str | None = None
    context: VectorSearchResponse | None = None
    videos: VideosResponse | None = None
    warnings: list[str] = []
