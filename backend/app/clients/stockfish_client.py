"""Accès au moteur Stockfish."""

from stockfish import Stockfish

from app.core.config import settings

_stockfish = Stockfish(path=settings.stockfish_path, depth=settings.stockfish_depth)


def evaluate_fen(fen: str) -> dict:
    """Évalue une position FEN avec Stockfish"""
    _stockfish.set_fen_position(fen)
    return _stockfish.get_evaluation()
