from fastapi import APIRouter, HTTPException

from app.core.errors import UpstreamError
from app.core.fen import InvalidFenError
from app.models.moves import MovesResponse
from app.services.moves_service import get_next_moves

router = APIRouter()


@router.get("/moves", summary="Récupérer les coups théoriques")
async def get_moves(fen: str) -> MovesResponse:
    """Renvoie la liste des coups disponibles pour une position donnée."""
    try:
        return await get_next_moves(fen)
    except InvalidFenError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except UpstreamError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
