from fastapi import APIRouter, HTTPException

from app.core.fen import InvalidFenError
from app.models.moves import MovesResponse
from app.services.moves_service import get_next_moves

router = APIRouter()


@router.get("/moves")
async def get_moves(fen: str) -> MovesResponse:
    """Renvoie la liste des coups disponibles pour une position donnée."""
    try:
        return await get_next_moves(fen)
    except InvalidFenError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc