from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Summary, Video


class VideoRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, video: Video) -> Video:
        self.db.add(video)
        self.db.commit()
        self.db.refresh(video)
        return video

    def list_by_user(self, user_id: str) -> list[Video]:
        statement = (
            select(Video)
            .options(joinedload(Video.summary))
            .where(Video.user_id == user_id)
            .order_by(Video.created_at.desc())
        )
        return list(self.db.scalars(statement).unique().all())

    def get_by_id_for_user(self, video_id: str, user_id: str) -> Video | None:
        statement = (
            select(Video)
            .options(joinedload(Video.summary))
            .where(Video.id == video_id, Video.user_id == user_id)
        )
        return self.db.scalar(statement)

    def get_by_id(self, video_id: str) -> Video | None:
        statement = (
            select(Video)
            .options(joinedload(Video.summary).joinedload(Summary.summary_folders))
            .where(Video.id == video_id)
        )
        return self.db.scalar(statement)

    def delete(self, video: Video) -> bool:
        self.db.delete(video)
        self.db.commit()
        return True
