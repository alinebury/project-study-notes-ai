from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db_session
from app.core.responses import success_response
from app.models import User
from app.schemas.video import CreateVideoRequest, VideoResponse
from app.services.video_service import VideoService


router = APIRouter(prefix="/videos", tags=["videos"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_video(
    payload: CreateVideoRequest,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db_session)],
):
    print(
        "[videos_endpoint] create_video.input:",
        {"user_id": user.id, "youtube_url": payload.youtube_url},
        flush=True,
    )
    video = VideoService(db).create_video(user.id, payload)
    print(
        "[videos_endpoint] create_video.return:",
        {"video_id": video.id, "title": video.title, "status": video.status.value},
        flush=True,
    )
    return success_response(VideoResponse.model_validate(video).model_dump(mode="json"), message="Vídeo criado com sucesso")


@router.get("")
def list_videos(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db_session)],
):
    videos = VideoService(db).list_videos(user.id)
    data = [VideoResponse.model_validate(video).model_dump(mode="json") for video in videos]
    return success_response({"items": data}, message="Vídeos carregados com sucesso")


@router.delete("/{video_id}")
def delete_video(
    video_id: str,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db_session)],
):
    VideoService(db).delete_video(user.id, video_id)
    return success_response({"success": True}, message="Vídeo excluído com sucesso")
