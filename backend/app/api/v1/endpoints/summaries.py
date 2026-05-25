from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db_session
from app.core.responses import success_response
from app.models import User
from app.schemas.summary import SummaryResponse
from app.services.video_service import VideoService


router = APIRouter(prefix="/summaries", tags=["summaries"])


@router.get("/{video_id}")
def get_summary(
    video_id: str,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db_session)],
):
    summary = VideoService(db).get_summary(user.id, video_id)
    return success_response(SummaryResponse.model_validate(summary).model_dump(mode="json"), message="Resumo carregado com sucesso")
