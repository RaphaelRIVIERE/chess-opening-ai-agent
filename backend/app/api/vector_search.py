"""Router de recherche vectorielle : contexte Wikichess pour une ouverture."""

from fastapi import APIRouter, HTTPException

from app.models.rag import VectorSearchResponse
from app.services.rag_service import search_opening_context

router = APIRouter()


@router.get("/vector-search")
def vector_search(query: str) -> VectorSearchResponse:
    """Renvoie les passages Wikichess les plus pertinents pour la requête donnée."""
    if not query.strip():
        raise HTTPException(status_code=422, detail="Le paramètre query est vide")
    return search_opening_context(query)
