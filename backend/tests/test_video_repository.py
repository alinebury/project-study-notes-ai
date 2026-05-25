from sqlalchemy import select

from app.models import Folder, Summary, SummaryFolder, User, Video, VideoStatus
from app.repositories.video_repository import VideoRepository


def test_get_by_id_returns_video_with_summary(db_session_factory):
    session = db_session_factory()
    user = User(name="Aline", email="aline@example.com", password_hash="hashed")
    video = Video(
        user=user,
        youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        title="AI Study Session",
        status=VideoStatus.COMPLETED,
        thumbnail_url="https://img.youtube.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
    )
    summary = Summary(
        video=video,
        summary="Resumo",
        cornell_questions=["Q1"],
        cornell_notes=["N1"],
        final_summary="Final",
        topics=["Topic"],
    )
    session.add_all([user, video, summary])
    session.commit()

    repository = VideoRepository(session)
    result = repository.get_by_id(video.id)

    assert result is not None
    assert result.id == video.id
    assert result.summary is not None
    assert result.summary.id == summary.id

    session.close()


def test_delete_removes_video_and_related_entities(db_session_factory):
    session = db_session_factory()
    user = User(name="Aline", email="aline@example.com", password_hash="hashed")
    folder = Folder(name="Physics", user=user)
    video = Video(
        user=user,
        youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        title="AI Study Session",
        status=VideoStatus.COMPLETED,
        thumbnail_url="https://img.youtube.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
    )
    summary = Summary(
        video=video,
        summary="Resumo",
        cornell_questions=["Q1"],
        cornell_notes=["N1"],
        final_summary="Final",
        topics=["Topic"],
    )
    summary_folder = SummaryFolder(summary=summary, folder=folder)
    session.add_all([user, folder, video, summary, summary_folder])
    session.commit()

    repository = VideoRepository(session)
    video_to_delete = repository.get_by_id(video.id)
    deleted = repository.delete(video_to_delete)

    assert deleted is True
    assert session.scalar(select(Video).where(Video.id == video.id)) is None
    assert session.scalar(select(Summary).where(Summary.video_id == video.id)) is None
    assert session.scalar(select(SummaryFolder).where(SummaryFolder.summary_id == summary.id)) is None

    session.close()
