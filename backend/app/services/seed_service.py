from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import Folder, Summary, SummaryFolder, User, Video, VideoStatus


def seed_database(db: Session) -> None:
    existing_user = db.query(User).filter(User.email == "demo@studynotes.ai").first()
    if existing_user:
        return

    user = User(
        name="Demo User",
        email="demo@studynotes.ai",
        password_hash=hash_password("Password123"),
    )
    db.add(user)
    db.flush()

    video = Video(
        user_id=user.id,
        youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        title="Foundations of AI Study Workflow",
        status=VideoStatus.COMPLETED,
        thumbnail_url="https://img.youtube.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
    )
    db.add(video)
    db.flush()

    summary = Summary(
        video_id=video.id,
        summary="A demo summary showing how the Study Notes AI MVP transforms a video into structured study assets.",
        cornell_questions=[
            "What is the main problem solved by the workflow?",
            "How does Cornell note structure improve retention?",
            "Which follow-up actions should the learner take?",
        ],
        cornell_notes=[
            "The platform converts passive video consumption into an active study flow.",
            "Cornell sections separate prompts, notes and recap to improve review quality.",
            "The dashboard keeps the study history organized for later retrieval.",
        ],
        final_summary="Use video summaries, Cornell notes and topic segmentation to study faster with less friction.",
        topics=[
            "Video summarization",
            "Cornell notes",
            "Study organization",
        ],
    )
    db.add(summary)
    db.flush()

    folder = Folder(user_id=user.id, name="Getting Started")
    db.add(folder)
    db.flush()

    db.add(SummaryFolder(summary_id=summary.id, folder_id=folder.id))
    db.commit()
