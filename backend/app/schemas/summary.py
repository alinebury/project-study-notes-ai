from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    video_id: str
    summary: str
    cornell_questions: list[str]
    cornell_notes: list[str]
    final_summary: str
    topics: list[str]
    created_at: datetime
