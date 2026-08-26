"""Tests du graphe complet : vérifie que le routage Lichess/Stockfish est correct."""

import asyncio

from app.agent import nodes
from app.agent.graph import agent_graph
from app.core.errors import UpstreamError
from app.models.evaluation import EvaluationResponse
from app.models.moves import Move, MovesResponse
from app.models.rag import VectorSearchResponse
from app.models.videos import VideosResponse

FEN_DEPART = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

MOVES_AVEC_THEORIE = MovesResponse(
    white=5000,
    draws=2000,
    black=4500,
    moves=[Move(uci="e2e4", san="e4", averageRating=1800, white=3000, draws=1000, black=2500)],
    topGames=[],
    opening={"eco": "B00", "name": "King's Pawn Game"},
)

MOVES_HORS_THEORIE = MovesResponse(white=0, draws=0, black=0, moves=[], topGames=[], opening=None)


def _etat_initial() -> dict:
    return {
        "fen": FEN_DEPART,
        "source": "lichess",
        "moves": None,
        "evaluation": None,
        "opening_name": None,
        "context": None,
        "videos": None,
        "warnings": [],
    }


def _mock_enrichissement(monkeypatch):
    """Neutralise Milvus et YouTube : ces tests portent sur le routage, pas l'enrichissement."""

    def contexte_vide(query: str, limit: int = 5) -> VectorSearchResponse:
        return VectorSearchResponse(query=query, results=[])

    monkeypatch.setattr(nodes, "search_opening_context", contexte_vide)

    async def videos_vides(opening: str) -> VideosResponse:
        return VideosResponse(opening=opening, videos=[])

    monkeypatch.setattr(nodes, "get_videos", videos_vides)


def test_theorie_connue_n_appelle_pas_stockfish(monkeypatch):
    """Quand Lichess a des coups théoriques, le graphe ne doit pas passer par Stockfish."""

    async def moves_qui_reussit(fen: str) -> MovesResponse:
        return MOVES_AVEC_THEORIE

    def stockfish_qui_ne_doit_pas_etre_appele(fen: str):
        raise AssertionError("evaluate_position ne doit pas être appelé en théorie connue")

    monkeypatch.setattr(nodes, "get_next_moves", moves_qui_reussit)
    monkeypatch.setattr(nodes, "evaluate_position", stockfish_qui_ne_doit_pas_etre_appele)
    _mock_enrichissement(monkeypatch)

    resultat = asyncio.run(agent_graph.ainvoke(_etat_initial()))

    assert resultat["source"] == "lichess"
    assert resultat["evaluation"] is None
    assert resultat["moves"] == MOVES_AVEC_THEORIE


def test_hors_theorie_bascule_vers_stockfish(monkeypatch):
    """Sans coup théorique, le graphe doit évaluer la position avec Stockfish."""

    async def moves_qui_reussit(fen: str) -> MovesResponse:
        return MOVES_HORS_THEORIE

    monkeypatch.setattr(nodes, "get_next_moves", moves_qui_reussit)
    monkeypatch.setattr(
        nodes, "evaluate_position", lambda fen: EvaluationResponse(type="cp", value=10)
    )
    _mock_enrichissement(monkeypatch)

    resultat = asyncio.run(agent_graph.ainvoke(_etat_initial()))

    assert resultat["source"] == "stockfish"
    assert resultat["evaluation"].value == 10


def test_lichess_indisponible_bascule_aussi_vers_stockfish(monkeypatch):
    """Un Lichess en échec doit être traité comme "hors théorie", pas comme une panne totale."""

    async def moves_qui_echoue(fen: str) -> MovesResponse:
        raise UpstreamError("Lichess n'a pas répondu à temps")

    monkeypatch.setattr(nodes, "get_next_moves", moves_qui_echoue)
    monkeypatch.setattr(
        nodes, "evaluate_position", lambda fen: EvaluationResponse(type="cp", value=0)
    )
    _mock_enrichissement(monkeypatch)

    resultat = asyncio.run(agent_graph.ainvoke(_etat_initial()))

    assert resultat["source"] == "stockfish"
    assert any("Lichess" in warning for warning in resultat["warnings"])


def test_lichess_et_stockfish_indisponibles_ne_fait_pas_planter_le_graphe(monkeypatch):
    """Même si Lichess et Stockfish échouent tous les deux, le graphe doit renvoyer un
    résultat dégradé (avec warnings) plutôt que de lever une exception."""

    async def moves_qui_echoue(fen: str) -> MovesResponse:
        raise UpstreamError("Lichess n'a pas répondu à temps")

    def evaluation_qui_echoue(fen: str):
        raise UpstreamError("Stockfish indisponible")

    monkeypatch.setattr(nodes, "get_next_moves", moves_qui_echoue)
    monkeypatch.setattr(nodes, "evaluate_position", evaluation_qui_echoue)
    _mock_enrichissement(monkeypatch)

    resultat = asyncio.run(agent_graph.ainvoke(_etat_initial()))

    assert resultat["moves"] is None
    assert resultat["evaluation"] is None
    assert any("Lichess" in warning for warning in resultat["warnings"])
    assert any("Stockfish" in warning for warning in resultat["warnings"])
