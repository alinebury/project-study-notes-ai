from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import VideoStatus
from app.schemas.summary import SummaryResponse


class CreateVideoRequest(BaseModel):
    youtube_url: str = Field(min_length=10, max_length=2048)

    @field_validator("youtube_url")
    @classmethod
    def validate_youtube_url(cls, value: str) -> str:
        allowed_hosts = ("youtube.com", "www.youtube.com", "youtu.be")
        if not any(host in value for host in allowed_hosts):
            raise ValueError("Apenas URLs do YouTube são suportadas")
        return value


class VideoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    youtube_url: str
    title: str
    status: VideoStatus
    thumbnail_url: str | None
    duration_seconds: int | None
    created_at: datetime
    summary: SummaryResponse | None = None


class VideoListResponse(BaseModel):
    items: list[VideoResponse]
