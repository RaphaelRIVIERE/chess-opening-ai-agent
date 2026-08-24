from fastapi import APIRouter

from app.models.moves import MovesResponse
from app.services.moves_service import get_next_moves

router = APIRouter()


@router.get("/moves")
async def get_moves(fen: str) -> MovesResponse:
    """Renvoie la liste des coups disponibles pour une position donnée."""
    return await get_next_moves(fen)