"""Accès au moteur Stockfish."""

from stockfish import Stockfish

from app.core.config import settings

# Le moteur est lancé à la première évaluation, pas à l'import du module : ça
# évite de dépendre du binaire Stockfish juste pour lancer les tests (même
# principe que milvus_client.py pour Milvus).
_stockfish: Stockfish | None = None


def evaluate_fen(fen: str) -> dict:
    """Évalue une position FEN avec Stockfish"""
    global _stockfish
    if _stockfish is None:
        _stockfish = Stockfish(path=settings.stockfish_path, depth=settings.stockfish_depth)
    _stockfish.set_fen_position(fen)
    return _stockfish.get_evaluation()
