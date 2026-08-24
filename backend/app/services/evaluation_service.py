"""Logique métier de l'évaluation de position."""

from app.clients.stockfish_client import evaluate_fen
from app.core.fen import validate_fen
from app.models.evaluation import EvaluationResponse


def evaluate_position(fen: str) -> EvaluationResponse:
    """Valide le FEN puis renvoie l'évaluation Stockfish de la position."""
    validate_fen(fen)
    raw_evaluation = evaluate_fen(fen)
    return EvaluationResponse(**raw_evaluation)
