from typing import Any

from fastapi import APIRouter
import httpx

from app.core.config import settings

router = APIRouter()

EXPLORER_MASTER_URL = settings.lichess_base_url + "/masters"


def _lichess_headers() -> dict[str, str]:
    """Construit les headers HTTP, avec le token Lichess s'il est défini."""
    if settings.lichess_token:
        return {"Authorization": f"Bearer {settings.lichess_token}"}
    return {}


@router.get("/moves")
async def get_moves(fen: str) -> dict[str, Any]:
    """Renvoie la liste des coups disponibles pour une position donnée."""
    params = {"fen": fen}

    async with httpx.AsyncClient(timeout=settings.lichess_timeout) as client:
        response = await client.get(
            EXPLORER_MASTER_URL, params=params, headers=_lichess_headers()
        )
        response.raise_for_status()
        return response.json()