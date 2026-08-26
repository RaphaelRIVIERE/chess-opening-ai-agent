from pydantic import BaseModel


class VideoOut(BaseModel):
    video_id: str
    title: str
    channel: str
    url: str
    thumbnail_url: str | None = None


class VideosResponse(BaseModel):
    opening: str
    videos: list[VideoOut]
