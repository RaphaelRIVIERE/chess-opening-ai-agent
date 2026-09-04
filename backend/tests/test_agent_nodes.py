"""Tests des nœuds du graphe : chaque nœud, isolé, avec ses services mockés."""

import asyncio

from app.agent import nodes
from app.core.errors import UpstreamError
from app.models.evaluation import EvaluationResponse
from app.models.moves import MovesResponse
from app.models.rag import Chunk, VectorSearchResponse
from app.models.videos import VideoOut, VideosResponse

FEN_DEPART = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

MOVES_AVEC_THEORIE = MovesResponse(
    white=5000,
    draws=2000,
    black=4500,
    moves=[],
    topGames=[],
    opening={"eco": "B00", "name": "King's Pawn Game"},
)

MOVES_SANS_OPENING = MovesResponse(white=0, draws=0, black=0, moves=[], topGames=[], opening=None)


def _etat_de_base(**overrides) -> dict:
    etat = {
        "fen": FEN_DEPART,
        "source": "lichess",
        "moves": None,
        "evaluation": None,
        "opening_name": None,
        "context": None,
        "videos": None,
        "warnings": [],
    }
    etat.update(overrides)
    return etat


def test_fetch_moves_extrait_le_nom_de_l_ouverture(monkeypatch):
    """Quand Lichess renvoie une ouverture reconnue, son nom alimente l'état."""

    async def fetch_qui_reussit(fen: str) -> MovesResponse:
        return MOVES_AVEC_THEORIE

    monkeypatch.setattr(nodes, "get_next_moves", fetch_qui_reussit)

    resultat = asyncio.run(nodes.fetch_moves(_etat_de_base()))

    assert resultat["moves"] == MOVES_AVEC_THEORIE
    assert resultat["opening_name"] == "King's Pawn Game"


def test_fetch_moves_sans_ouverture_reconnue(monkeypatch):
    """Si Lichess ne reconnaît pas d'ouverture, opening_name reste vide."""

    async def fetch_qui_reussit(fen: str) -> MovesResponse:
        return MOVES_SANS_OPENING

    monkeypatch.setattr(nodes, "get_next_moves", fetch_qui_reussit)

    resultat = asyncio.run(nodes.fetch_moves(_etat_de_base()))

    assert resultat["opening_name"] is None


def test_fetch_moves_indisponible_bascule_sans_lever_d_exception(monkeypatch):
    """Un Lichess en échec ne doit pas faire planter le nœud, juste noter l'échec."""

    async def fetch_qui_echoue(fen: str) -> MovesResponse:
        raise UpstreamError("Lichess n'a pas répondu à temps")

    monkeypatch.setattr(nodes, "get_next_moves", fetch_qui_echoue)

    resultat = asyncio.run(nodes.fetch_moves(_etat_de_base()))

    assert resultat["moves"] is None
    assert "Lichess" in resultat["warnings"][0]


def test_evaluate_renvoie_l_evaluation_et_bascule_la_source(monkeypatch):
    """Le nœud d'évaluation Stockfish marque la source comme "stockfish"."""

    monkeypatch.setattr(
        nodes, "evaluate_position", lambda fen: EvaluationResponse(type="cp", value=25)
    )

    resultat = nodes.evaluate(_etat_de_base())

    assert resultat["evaluation"].value == 25
    assert resultat["source"] == "stockfish"


def test_evaluate_indisponible_ne_leve_pas(monkeypatch):
    """Un Stockfish en échec ne doit pas faire planter le nœud, juste noter l'échec."""

    def evaluation_qui_echoue(fen: str):
        raise UpstreamError("Stockfish indisponible : binaire introuvable")

    monkeypatch.setattr(nodes, "evaluate_position", evaluation_qui_echoue)

    resultat = nodes.evaluate(_etat_de_base())

    assert resultat["evaluation"] is None
    assert resultat["source"] == "stockfish"
    assert "Stockfish" in resultat["warnings"][0]


def test_fetch_context_sans_ouverture_ne_cherche_rien(monkeypatch):
    """Sans nom d'ouverture identifié, le nœud RAG ne doit pas appeler Milvus."""

    def recherche_qui_ne_doit_pas_etre_appelee(query: str, limit: int = 5):
        raise AssertionError("search_opening_context ne doit pas être appelé")

    monkeypatch.setattr(nodes, "search_opening_context", recherche_qui_ne_doit_pas_etre_appelee)

    resultat = nodes.fetch_context(_etat_de_base(opening_name=None))

    assert resultat["context"] is None


def test_fetch_context_avec_ouverture(monkeypatch):
    """Avec un nom d'ouverture, le nœud RAG renvoie le contexte Wikichess trouvé."""

    reponse = VectorSearchResponse(
        query="Italienne", results=[Chunk(text="...", opening_name="Italienne")]
    )
    monkeypatch.setattr(nodes, "search_opening_context", lambda query, limit=5: reponse)

    resultat = nodes.fetch_context(_etat_de_base(opening_name="Italienne"))

    assert resultat["context"] == reponse


def test_fetch_context_indisponible_ne_leve_pas(monkeypatch):
    """Un Milvus en échec ne doit pas faire planter le nœud, juste noter l'échec."""

    def recherche_qui_echoue(query: str, limit: int = 5):
        raise UpstreamError("Milvus injoignable")

    monkeypatch.setattr(nodes, "search_opening_context", recherche_qui_echoue)

    resultat = nodes.fetch_context(_etat_de_base(opening_name="Italienne"))

    assert resultat["context"] is None
    assert "Wikichess" in resultat["warnings"][0]


def test_fetch_videos_sans_ouverture_ne_cherche_rien(monkeypatch):
    """Sans nom d'ouverture identifié, le nœud vidéos ne doit pas appeler YouTube."""

    async def recherche_qui_ne_doit_pas_etre_appelee(opening: str):
        raise AssertionError("get_videos ne doit pas être appelé")

    monkeypatch.setattr(nodes, "get_videos", recherche_qui_ne_doit_pas_etre_appelee)

    resultat = asyncio.run(nodes.fetch_videos(_etat_de_base(opening_name=None)))

    assert resultat["videos"] is None


def test_fetch_videos_avec_ouverture(monkeypatch):
    """Avec un nom d'ouverture, le nœud vidéos renvoie les vidéos trouvées."""

    reponse = VideosResponse(
        opening="Italienne",
        videos=[VideoOut(video_id="abc", title="t", channel="c", url="u")],
    )

    async def recherche_qui_reussit(opening: str) -> VideosResponse:
        return reponse

    monkeypatch.setattr(nodes, "get_videos", recherche_qui_reussit)

    resultat = asyncio.run(nodes.fetch_videos(_etat_de_base(opening_name="Italienne")))

    assert resultat["videos"] == reponse


def test_fetch_videos_indisponible_ne_leve_pas(monkeypatch):
    """Un YouTube en échec ne doit pas faire planter le nœud, juste noter l'échec."""

    async def recherche_qui_echoue(opening: str) -> VideosResponse:
        raise UpstreamError("YouTube n'a pas répondu à temps")

    monkeypatch.setattr(nodes, "get_videos", recherche_qui_echoue)

    resultat = asyncio.run(nodes.fetch_videos(_etat_de_base(opening_name="Italienne")))

    assert resultat["videos"] is None
    assert "YouTube" in resultat["warnings"][0]
