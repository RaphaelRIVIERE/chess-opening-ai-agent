"""Logique métier de l'évaluation de position."""

import chess

from app.clients.stockfish_client import evaluate_fen
from app.models.evaluation import EvaluationResponse


class InvalidFenError(ValueError):
    """FEN mal formé ou position illégale."""


def evaluate_position(fen: str) -> EvaluationResponse:
    """Valide le FEN puis renvoie l'évaluation Stockfish de la position."""
    try:
        chess.Board(fen)
    except ValueError as exc:
        raise InvalidFenError(f"FEN invalide : {fen}") from exc

    raw_evaluation = evaluate_fen(fen)
    return EvaluationResponse(**raw_evaluation)
