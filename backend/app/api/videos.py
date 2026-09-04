from fastapi import APIRouter, HTTPException

from app.core.errors import UpstreamError
from app.models.videos import VideosResponse
from app.services.videos_service import get_videos

router = APIRouter()


@router.get("/videos/{opening}", summary="Récupérer des vidéos")
async def get_opening_videos(opening: str) -> VideosResponse:
    """Renvoie des vidéos YouTube pertinentes pour l'ouverture donnée."""
    try:
        return await get_videos(opening)
    except UpstreamError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
