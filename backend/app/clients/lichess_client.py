"""Accès à l'API Lichess (explorateur d'ouvertures)."""

import httpx

from app.core.config import settings

EXPLORER_MASTER_URL = settings.lichess_base_url + "/masters"


def _lichess_headers() -> dict[str, str]:
    """Construit les headers HTTP, avec le token Lichess s'il est défini."""
    if settings.lichess_token:
        return {"Authorization": f"Bearer {settings.lichess_token.get_secret_value()}"}
    return {}


async def fetch_next_moves(fen: str) -> dict:
    """Appelle l'explorateur d'ouvertures Lichess pour une position FEN."""
    params = {"fen": fen}

    async with httpx.AsyncClient(timeout=settings.lichess_timeout) as client:
        response = await client.get(
            EXPLORER_MASTER_URL, params=params, headers=_lichess_headers()
        )
        response.raise_for_status()
        return response.json()
