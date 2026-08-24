"""Erreurs métier communes aux appels externes (Lichess, Stockfish, YouTube)."""


class UpstreamError(Exception):
    """Un service externe n'a pas répondu correctement (timeout, 429, 5xx)."""
