"""Logique métier de la recherche vectorielle RAG (Wikichess dans Milvus)."""

from pymilvus import MilvusException

from app.clients.milvus_client import search_chunks
from app.core.errors import UpstreamError
from app.models.rag import Chunk, VectorSearchResponse


def search_opening_context(query: str, limit: int = 5) -> VectorSearchResponse:
    """Cherche les passages Wikichess les plus pertinents pour la requête donnée."""
    try:
        raw_chunks = search_chunks(query, limit=limit)
    except MilvusException as exc:
        raise UpstreamError("Milvus n'a pas répondu à temps") from exc
    chunks = [Chunk(**chunk) for chunk in raw_chunks]
    return VectorSearchResponse(query=query, results=chunks)
