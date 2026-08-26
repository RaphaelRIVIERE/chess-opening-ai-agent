import httpx

from app.clients.youtube_client import search_videos
from app.core.errors import UpstreamError
from app.models.videos import VideoOut, VideosResponse


def _build_query(opening: str) -> str:
    return f"{opening} chess opening tutorial"


async def get_videos(opening: str) -> VideosResponse:
    """Cherche des vidéos YouTube pertinentes pour une ouverture donnée."""
    query = _build_query(opening)
    try:
        data = await search_videos(query)
    except httpx.TimeoutException as exc:
        raise UpstreamError("YouTube n'a pas répondu à temps") from exc
    except httpx.HTTPStatusError as exc:
        raise UpstreamError(f"YouTube a répondu {exc.response.status_code}") from exc

    videos = [
        VideoOut(
            video_id=item["id"]["videoId"],
            title=item["snippet"]["title"],
            channel=item["snippet"]["channelTitle"],
            url=f"https://www.youtube.com/watch?v={item['id']['videoId']}",
            thumbnail_url=item["snippet"].get("thumbnails", {}).get("default", {}).get("url"),
        )
        for item in data.get("items", [])
    ]
    return VideosResponse(opening=opening, videos=videos)
