"""Tests de videos_service : cas nominal, aucune vidéo, erreurs YouTube."""

import asyncio

import httpx
import pytest

from app.core.errors import UpstreamError
from app.models.videos import VideosResponse
from app.services import videos_service

OUVERTURE = "sicilian defense"

REPONSE_YOUTUBE_VALIDE = {
    "items": [
        {
            "id": {"videoId": "abc123"},
            "snippet": {
                "title": "Sicilian Defense Explained",
                "channelTitle": "GothamChess",
                "thumbnails": {"default": {"url": "https://i.ytimg.com/vi/abc123/default.jpg"}},
            },
        }
    ]
}

REPONSE_YOUTUBE_VIDE = {"items": []}


def test_cas_nominal_renvoie_videos_response(monkeypatch):
    """Avec une réponse YouTube correcte, on obtient un VideosResponse cohérent."""

    async def search_qui_reussit(query: str, max_results: int = 5) -> dict:
        return REPONSE_YOUTUBE_VALIDE

    monkeypatch.setattr(videos_service, "search_videos", search_qui_reussit)

    resultat = asyncio.run(videos_service.get_videos(OUVERTURE))

    assert isinstance(resultat, VideosResponse)
    assert resultat.opening == OUVERTURE
    assert len(resultat.videos) == 1
    assert resultat.videos[0].video_id == "abc123"
    assert resultat.videos[0].title == "Sicilian Defense Explained"
    assert resultat.videos[0].url == "https://www.youtube.com/watch?v=abc123"


def test_aucune_video_renvoie_liste_vide(monkeypatch):
    """Aucune vidéo trouvée n'est pas une erreur, juste une liste vide."""

    async def search_sans_resultat(query: str, max_results: int = 5) -> dict:
        return REPONSE_YOUTUBE_VIDE

    monkeypatch.setattr(videos_service, "search_videos", search_sans_resultat)

    resultat = asyncio.run(videos_service.get_videos(OUVERTURE))

    assert resultat.videos == []


def test_timeout_youtube_leve_upstream_error(monkeypatch):
    """Un timeout YouTube doit devenir une UpstreamError, pas une exception brute."""

    async def search_qui_timeout(query: str, max_results: int = 5) -> dict:
        raise httpx.TimeoutException("délai dépassé")

    monkeypatch.setattr(videos_service, "search_videos", search_qui_timeout)

    with pytest.raises(UpstreamError):
        asyncio.run(videos_service.get_videos(OUVERTURE))


def test_quota_depasse_leve_upstream_error(monkeypatch):
    """Un 403 (quota YouTube dépassé) doit devenir une UpstreamError."""

    async def search_qui_403(query: str, max_results: int = 5) -> dict:
        request = httpx.Request("GET", "https://example.com")
        response = httpx.Response(403, request=request)
        raise httpx.HTTPStatusError("quota dépassé", request=request, response=response)

    monkeypatch.setattr(videos_service, "search_videos", search_qui_403)

    with pytest.raises(UpstreamError):
        asyncio.run(videos_service.get_videos(OUVERTURE))
