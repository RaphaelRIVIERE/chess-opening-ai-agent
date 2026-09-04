"""Accès à Milvus pour la recherche vectorielle sur les articles Wikichess."""

from pymilvus import MilvusClient
from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.core.rag_constants import COLLECTION_NAME, EMBEDDING_MODEL

# Connexion Milvus et modèle d'embeddings créés à la première recherche, pas à
# l'import du module : ça évite de dépendre de Milvus juste pour lancer les tests.
_client: MilvusClient | None = None
_model: SentenceTransformer | None = None


def search_chunks(query: str, limit: int = 5) -> list[dict]:
    """Cherche dans Milvus les chunks Wikichess les plus proches du texte donné."""
    global _client, _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    if _client is None:
        _client = MilvusClient(uri=f"http://{settings.milvus_host}:{settings.milvus_port}")

    embedding = _model.encode(query, normalize_embeddings=True).tolist()
    hits = _client.search(
        collection_name=COLLECTION_NAME,
        data=[embedding],
        limit=limit,
        output_fields=["text", "opening_name"],
        timeout=settings.milvus_timeout,
    )[0]
    return [hit["entity"] for hit in hits]
