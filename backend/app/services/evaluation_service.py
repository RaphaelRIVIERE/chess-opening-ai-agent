"""Logique métier de l'évaluation de position."""

from stockfish import StockfishException

from app.clients.stockfish_client import evaluate_fen
from app.core.errors import UpstreamError
from app.core.fen import validate_fen
from app.models.evaluation import EvaluationResponse


def evaluate_position(fen: str) -> EvaluationResponse:
    """Valide le FEN puis renvoie l'évaluation Stockfish de la position."""
    validate_fen(fen)
    try:
        raw_evaluation = evaluate_fen(fen)
    except (OSError, StockfishException) as exc:
        raise UpstreamError(f"Stockfish indisponible : {exc}") from exc
    return EvaluationResponse(**raw_evaluation)
