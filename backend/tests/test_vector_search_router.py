"""Tests du router vector_search.py : validation d'entrée et erreurs Milvus."""

from fastapi.testclient import TestClient

from app.api import vector_search
from app.core.errors import UpstreamError
from app.main import app
from app.models.rag import Chunk, VectorSearchResponse

client = TestClient(app)


def test_vector_search_avec_query_vide_renvoie_422():
    """Une query vide ne doit pas déclencher de recherche Milvus, juste un 422."""
    response = client.get("/api/v1/vector-search", params={"query": "  "})

    assert response.status_code == 422


def test_vector_search_cas_nominal(monkeypatch):
    """Une recherche qui aboutit renvoie les passages Wikichess trouvés."""
    reponse = VectorSearchResponse(
        query="italienne", results=[Chunk(text="...", opening_name="Italienne")]
    )
    monkeypatch.setattr(vector_search, "search_opening_context", lambda query: reponse)

    response = client.get("/api/v1/vector-search", params={"query": "italienne"})

    assert response.status_code == 200
    assert response.json()["results"][0]["opening_name"] == "Italienne"


def test_vector_search_milvus_indisponible_renvoie_502(monkeypatch):
    """Une UpstreamError venant du service doit devenir un 502, pas un 500 générique."""

    def recherche_qui_echoue(query: str):
        raise UpstreamError("Milvus n'a pas répondu à temps")

    monkeypatch.setattr(vector_search, "search_opening_context", recherche_qui_echoue)

    response = client.get("/api/v1/vector-search", params={"query": "italienne"})

    assert response.status_code == 502
