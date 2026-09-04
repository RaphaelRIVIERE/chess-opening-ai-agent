"""Schémas Pydantic pour l'évaluation de position."""

from pydantic import BaseModel


class EvaluationResponse(BaseModel):
    """Évaluation d'une position par Stockfish."""

    type: str
    value: int
