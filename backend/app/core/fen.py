"""Validation des FEN."""

import chess


class InvalidFenError(ValueError):
    """FEN mal formé ou position illégale."""


def validate_fen(fen: str) -> None:
    """Vérifie que le FEN est valide, lève InvalidFenError sinon."""
    try:
        chess.Board(fen)
    except ValueError as exc:
        raise InvalidFenError(f"FEN invalide : {fen}") from exc
