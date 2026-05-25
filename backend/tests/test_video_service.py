from unittest.mock import Mock
import json

import httpx
import pytest
from fastapi import HTTPException, status

from app.core.config import Settings
from app.schemas.video import CreateVideoRequest
from app.services.video_service import VideoService


def _build_service():
    service = VideoService(Mock())
    service.videos = Mock()
    service.summaries = Mock()
    service.settings = Settings(
        DATABASE_URL="sqlite:///./test.db",
        OPENROUTER_API_KEY=None,
    )
    return service


def _build_video(video_id: str = "video-1", user_id: str = "user-1"):
    return type("VideoStub", (), {"id": video_id, "user_id": user_id})()


def test_create_video_uses_youtube_title():
    service = _build_service()
    payload = CreateVideoRequest(youtube_url="https://www.youtube.com/watch?v=-kx_vOrlY40")
    created_video = type("VideoStub", (), {"id": "video-db-id"})()
    hydrated_video = type("VideoStub", (), {"id": "video-db-id", "title": "Mitose - Brasil Escola"})()

    service._fetch_youtube_title = Mock(return_value="Mitose - Brasil Escola")
    service._fetch_youtube_duration = Mock(return_value=542)
    service._generate_summary = Mock(
        return_value={
            "title": "Mitose - Brasil Escola",
            "summary": "Resumo gerado",
            "cornell_questions": ["Q1", "Q2", "Q3"],
            "cornell_notes": ["N1", "N2", "N3"],
            "final_summary": "Resumo final",
            "topics": ["T1", "T2", "T3"],
            "thumbnail_url": "https://img.youtube.com/vi/-kx_vOrlY40/hqdefault.jpg",
        }
    )
    service.videos.create.return_value = created_video
    service.videos.get_by_id_for_user.return_value = hydrated_video

    result = service.create_video("user-1", payload)

    service._fetch_youtube_title.assert_called_once_with(payload.youtube_url, "-kx_vOrlY40")
    service._fetch_youtube_duration.assert_called_once_with(payload.youtube_url, "-kx_vOrlY40")
    created_video_arg = service.videos.create.call_args.args[0]
    assert created_video_arg.title == "Mitose - Brasil Escola"
    assert created_video_arg.duration_seconds == 542
    assert result.title == "Mitose - Brasil Escola"


def test_create_video_falls_back_to_generated_title_when_fetch_fails():
    service = _build_service()
    payload = CreateVideoRequest(youtube_url="https://www.youtube.com/watch?v=-kx_vOrlY40")
    created_video = type("VideoStub", (), {"id": "video-db-id"})()
    fallback_video = type("VideoStub", (), {"id": "video-db-id", "title": "Video -KX_VO - AI Study Session"})()

    service._fetch_youtube_title = Mock(return_value=None)
    service._fetch_youtube_duration = Mock(return_value=None)
    service._generate_summary = Mock(
        return_value={
            "title": "Video -KX_VO - AI Study Session",
            "summary": "Resumo gerado",
            "cornell_questions": ["Q1", "Q2", "Q3"],
            "cornell_notes": ["N1", "N2", "N3"],
            "final_summary": "Resumo final",
            "topics": ["T1", "T2", "T3"],
            "thumbnail_url": "https://img.youtube.com/vi/-kx_vOrlY40/hqdefault.jpg",
        }
    )
    service.videos.create.return_value = created_video
    service.videos.get_by_id_for_user.return_value = fallback_video

    result = service.create_video("user-1", payload)

    created_video_arg = service.videos.create.call_args.args[0]
    assert created_video_arg.title == "Video -KX_VO - AI Study Session"
    assert created_video_arg.duration_seconds is None
    assert result.title == "Video -KX_VO - AI Study Session"


def test_fetch_youtube_duration_parses_length_seconds(monkeypatch):
    service = _build_service()

    def mock_get(*_args, **_kwargs):
        request = httpx.Request("GET", "https://www.youtube.com/watch?v=-kx_vOrlY40")
        html = '<html><body>"lengthSeconds":"814"</body></html>'
        return httpx.Response(200, text=html, request=request)

    monkeypatch.setattr(httpx, "get", mock_get)

    result = service._fetch_youtube_duration("https://www.youtube.com/watch?v=-kx_vOrlY40", "-kx_vOrlY40")

    assert result == 814


def test_generate_summary_uses_openrouter_when_mock_pipeline_is_disabled(monkeypatch):
    service = _build_service()
    service.settings.use_mock_pipeline = False
    service.settings.openrouter_api_key = "test-key"

    response_payload = {
        "choices": [
            {
                "message": {
                    "content": json.dumps(
                        {
                            "summary": "Resumo gerado pela IA.",
                            "cornell_questions": ["Pergunta 1", "Pergunta 2", "Pergunta 3"],
                            "cornell_notes": ["Nota 1", "Nota 2", "Nota 3"],
                            "final_summary": "Síntese final gerada pela IA.",
                            "topics": ["Citologia", "Células", "Introdução"],
                        }
                    )
                }
            }
        ]
    }

    def mock_post(*_args, **_kwargs):
        request = httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions")
        return httpx.Response(200, json=response_payload, request=request)

    monkeypatch.setattr(httpx, "post", mock_post)

    result = service._generate_summary(
        youtube_url="https://www.youtube.com/watch?v=-kx_vOrlY40",
        video_id="-kx_vOrlY40",
        video_title="Mitose - Brasil Escola",
    )

    assert result["summary"] == "Resumo gerado pela IA."
    assert result["final_summary"] == "Síntese final gerada pela IA."
    assert result["topics"] == ["Citologia", "Células", "Introdução"]


def test_generate_summary_falls_back_to_mock_when_api_key_is_missing():
    service = _build_service()
    service.settings.use_mock_pipeline = False
    service.settings.openrouter_api_key = None

    result = service._generate_summary(
        youtube_url="https://www.youtube.com/watch?v=-kx_vOrlY40",
        video_id="-kx_vOrlY40",
        video_title="Mitose - Brasil Escola",
    )

    assert result["summary"]
    assert result["final_summary"]
    assert result["topics"]


def test_create_video_logs_that_mock_pipeline_skips_real_ai_request(caplog):
    service = _build_service()
    service.settings.use_mock_pipeline = True
    payload = CreateVideoRequest(youtube_url="https://www.youtube.com/watch?v=-kx_vOrlY40")
    created_video = type("VideoStub", (), {"id": "video-db-id"})()
    hydrated_video = type("VideoStub", (), {"id": "video-db-id", "title": "Mitose - Brasil Escola"})()

    service._fetch_youtube_title = Mock(return_value="Mitose - Brasil Escola")
    service.videos.create.return_value = created_video
    service.videos.get_by_id_for_user.return_value = hydrated_video

    with caplog.at_level("INFO"):
        service.create_video("user-1", payload)

    assert "Iniciando geração de resumo para vídeo" in caplog.text
    assert "Fluxo mock ativo; requisição real para IA não será executada" in caplog.text


def test_fetch_youtube_title_logs_http_failures(caplog):
    service = _build_service()

    with caplog.at_level("INFO"):
        with pytest.MonkeyPatch.context() as monkeypatch:
            def mock_get(*_args, **_kwargs):
                raise httpx.HTTPError("timeout")

            monkeypatch.setattr(httpx, "get", mock_get)
            result = service._fetch_youtube_title("https://www.youtube.com/watch?v=-kx_vOrlY40", "-kx_vOrlY40")

    assert result is None
    assert "Iniciando busca do título do YouTube" in caplog.text
    assert "Não foi possível buscar o título do YouTube" in caplog.text


def test_delete_video_succeeds_and_logs(caplog):
    service = _build_service()
    video = _build_video()
    service.videos.get_by_id.return_value = video
    service.videos.delete.return_value = True

    with caplog.at_level("INFO"):
        service.delete_video("user-1", "video-1")

    service.videos.get_by_id.assert_called_once_with("video-1")
    service.videos.delete.assert_called_once_with(video)
    assert "Solicitação de exclusão de vídeo recebida" in caplog.text
    assert "Vídeo excluído com sucesso" in caplog.text


def test_delete_video_raises_not_found_when_video_does_not_exist():
    service = _build_service()
    service.videos.get_by_id.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        service.delete_video("user-1", "missing-video")

    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    assert exc_info.value.detail == "Vídeo não encontrado"


def test_delete_video_raises_forbidden_for_non_owner():
    service = _build_service()
    service.videos.get_by_id.return_value = _build_video(user_id="user-2")

    with pytest.raises(HTTPException) as exc_info:
        service.delete_video("user-1", "video-1")

    assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    assert exc_info.value.detail == "Você não tem permissão para excluir este vídeo"


def test_delete_video_raises_conflict_when_delete_does_not_complete():
    service = _build_service()
    video = _build_video()
    service.videos.get_by_id.return_value = video
    service.videos.delete.return_value = False

    with pytest.raises(HTTPException) as exc_info:
        service.delete_video("user-1", "video-1")

    assert exc_info.value.status_code == status.HTTP_409_CONFLICT
    assert exc_info.value.detail == "Conflito ao excluir vídeo"


def test_delete_video_wraps_unexpected_errors(caplog):
    service = _build_service()
    video = _build_video()
    service.videos.get_by_id.return_value = video
    service.videos.delete.side_effect = RuntimeError("database unavailable")

    with caplog.at_level("ERROR"):
        with pytest.raises(HTTPException) as exc_info:
            service.delete_video("user-1", "video-1")

    assert exc_info.value.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert exc_info.value.detail == "Erro interno ao excluir vídeo"
    assert "Erro inesperado ao excluir vídeo" in caplog.text
