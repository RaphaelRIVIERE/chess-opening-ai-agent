"""Tests de moves_service : cas nominal, FEN invalide, erreurs Lichess."""

import asyncio

import httpx
import pytest

from app.core.errors import UpstreamError
from app.core.fen import InvalidFenError
from app.models.moves import MovesResponse
from app.services import moves_service

FEN_DEPART = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
FEN_INVALIDE = "pas un fen valide"

REPONSE_LICHESS_VALIDE = {
    "white": 5000,
    "draws": 2000,
    "black": 4500,
    "moves": [
        {
            "uci": "e2e4",
            "san": "e4",
            "averageRating": 1800,
            "white": 3000,
            "draws": 1000,
            "black": 2500,
        }
    ],
    "topGames": [],
    "opening": {"eco": "B00", "name": "King's Pawn Game"},
}


def test_cas_nominal_renvoie_moves_response(monkeypatch):
    """Avec un FEN valide et une réponse Lichess correcte, on obtient un MovesResponse cohérent."""

    async def fetch_qui_reussit(fen: str) -> dict:
        return REPONSE_LICHESS_VALIDE

    monkeypatch.setattr(moves_service, "fetch_next_moves", fetch_qui_reussit)

    resultat = asyncio.run(moves_service.get_next_moves(FEN_DEPART))

    assert isinstance(resultat, MovesResponse)
    assert resultat.white == 5000
    assert resultat.moves[0].san == "e4"
    assert resultat.opening.eco == "B00"


def test_fen_invalide_leve_invalid_fen_error_sans_appeler_lichess(monkeypatch):
    """Un FEN invalide doit lever InvalidFenError sans jamais appeler Lichess."""

    async def fetch_qui_ne_doit_pas_etre_appele(fen: str) -> dict:
        raise AssertionError("fetch_next_moves ne doit pas être appelé pour un FEN invalide")

    monkeypatch.setattr(moves_service, "fetch_next_moves", fetch_qui_ne_doit_pas_etre_appele)

    with pytest.raises(InvalidFenError):
        asyncio.run(moves_service.get_next_moves(FEN_INVALIDE))


def test_timeout_lichess_leve_upstream_error(monkeypatch):
    """Un timeout Lichess doit devenir une UpstreamError, pas une exception brute."""

    async def fetch_qui_timeout(fen: str) -> dict:
        raise httpx.TimeoutException("délai dépassé")

    monkeypatch.setattr(moves_service, "fetch_next_moves", fetch_qui_timeout)

    with pytest.raises(UpstreamError):
        asyncio.run(moves_service.get_next_moves(FEN_DEPART))


def test_429_lichess_leve_upstream_error(monkeypatch):
    """Un 429 (rate limit) Lichess doit devenir une UpstreamError."""

    async def fetch_qui_429(fen: str) -> dict:
        request = httpx.Request("GET", "https://example.com")
        response = httpx.Response(429, request=request)
        raise httpx.HTTPStatusError("rate limit", request=request, response=response)

    monkeypatch.setattr(moves_service, "fetch_next_moves", fetch_qui_429)

    with pytest.raises(UpstreamError):
        asyncio.run(moves_service.get_next_moves(FEN_DEPART))
