from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Summary


class SummaryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, summary: Summary) -> Summary:
        self.db.add(summary)
        self.db.commit()
        self.db.refresh(summary)
        return summary

    def get_by_video_id(self, video_id: str) -> Summary | None:
        return self.db.scalar(select(Summary).where(Summary.video_id == video_id))
