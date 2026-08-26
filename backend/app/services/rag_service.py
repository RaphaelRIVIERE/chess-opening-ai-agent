"""Logique métier de la recherche vectorielle RAG (Wikichess dans Milvus)."""

from app.clients.milvus_client import search_chunks
from app.models.rag import Chunk, VectorSearchResponse


def search_opening_context(query: str, limit: int = 5) -> VectorSearchResponse:
    """Cherche les passages Wikichess les plus pertinents pour la requête donnée."""
    raw_chunks = search_chunks(query, limit=limit)
    chunks = [Chunk(**chunk) for chunk in raw_chunks]
    return VectorSearchResponse(query=query, results=chunks)
