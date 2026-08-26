"""Accès à l'API YouTube Data v3 (recherche de vidéos)."""

import httpx

from app.core.config import settings

YOUTUBE_SEARCH_URL = settings.youtube_base_url + "/search"


async def search_videos(query: str, max_results: int = 5) -> dict:
    """Cherche des vidéos YouTube pertinentes pour une requête donnée."""
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": max_results,
        "key": settings.youtube_api_key.get_secret_value() if settings.youtube_api_key else "",
    }

    async with httpx.AsyncClient(timeout=settings.youtube_timeout) as client:
        response = await client.get(YOUTUBE_SEARCH_URL, params=params)
        response.raise_for_status()
        return response.json()
