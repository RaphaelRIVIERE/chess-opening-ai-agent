"""Tests de rag_service : recherche vectorielle avec Milvus mocké."""

import pytest
from pymilvus import MilvusException

from app.core.errors import UpstreamError
from app.models.rag import VectorSearchResponse
from app.services import rag_service

CHUNKS_MILVUS = [
    {
        "text": "L'ouverture italienne commence par 1.e4 e5 2.Cf3 Cc6 3.Fc4.",
        "opening_name": "Italienne",
    },
]


def test_cas_nominal_renvoie_vector_search_response(monkeypatch):
    """Avec des chunks Milvus valides, on obtient un VectorSearchResponse cohérent."""

    def search_qui_reussit(query: str, limit: int = 5) -> list[dict]:
        return CHUNKS_MILVUS

    monkeypatch.setattr(rag_service, "search_chunks", search_qui_reussit)

    resultat = rag_service.search_opening_context("italienne")

    assert isinstance(resultat, VectorSearchResponse)
    assert resultat.query == "italienne"
    assert resultat.results[0].opening_name == "Italienne"


def test_aucun_resultat_renvoie_une_liste_vide(monkeypatch):
    """Si Milvus ne trouve rien, la réponse contient une liste de résultats vide."""

    def search_qui_ne_trouve_rien(query: str, limit: int = 5) -> list[dict]:
        return []

    monkeypatch.setattr(rag_service, "search_chunks", search_qui_ne_trouve_rien)

    resultat = rag_service.search_opening_context("ouverture inconnue")

    assert resultat.results == []


def test_milvus_indisponible_leve_upstream_error(monkeypatch):
    """Un Milvus en timeout ou en échec doit remonter une UpstreamError, pas l'erreur brute."""

    def search_qui_echoue(query: str, limit: int = 5) -> list[dict]:
        raise MilvusException(message="Milvus injoignable")

    monkeypatch.setattr(rag_service, "search_chunks", search_qui_echoue)

    with pytest.raises(UpstreamError):
        rag_service.search_opening_context("italienne")
