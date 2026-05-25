import pytest

from app.services.video_service import VideoService


async def _register_and_get_token(client) -> str:
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "name": "Aline",
            "email": "aline@example.com",
            "password": "Password123",
        },
    )
    return response.json()["data"]["access_token"]


async def _create_video(client, token: str) -> str:
    response = await client.post(
        "/api/v1/videos",
        headers={"Authorization": f"Bearer {token}"},
        json={"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
    )
    return response.json()["data"]["id"]


@pytest.mark.asyncio
async def test_create_video_generates_mock_summary(client):
    token = await _register_and_get_token(client)

    original_fetch_title = VideoService._fetch_youtube_title
    original_fetch_duration = VideoService._fetch_youtube_duration
    VideoService._fetch_youtube_title = lambda self, youtube_url, video_id: "Mitose - Brasil Escola"
    VideoService._fetch_youtube_duration = lambda self, youtube_url, video_id: 814
    try:
        response = await client.post(
            "/api/v1/videos",
            headers={"Authorization": f"Bearer {token}"},
            json={"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
        )
    finally:
        VideoService._fetch_youtube_title = original_fetch_title
        VideoService._fetch_youtube_duration = original_fetch_duration

    assert response.status_code == 201
    payload = response.json()["data"]
    assert payload["status"] == "completed"
    assert payload["title"] == "Mitose - Brasil Escola"
    assert payload["duration_seconds"] == 814
    assert payload["summary"]["final_summary"]
    assert payload["summary"]["topics"]


@pytest.mark.asyncio
async def test_create_video_rejects_invalid_url(client):
    token = await _register_and_get_token(client)

    response = await client.post(
        "/api/v1/videos",
        headers={"Authorization": f"Bearer {token}"},
        json={"youtube_url": "https://example.com/not-youtube"},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_videos_requires_authentication(client):
    response = await client.get("/api/v1/videos")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_delete_video_requires_authentication(client):
    response = await client.delete("/api/v1/videos/video-1")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_delete_video_rejects_invalid_token(client):
    response = await client.delete(
        "/api/v1/videos/video-1",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_delete_video_removes_item_from_library(client):
    token = await _register_and_get_token(client)
    video_id = await _create_video(client, token)

    response = await client.delete(
        f"/api/v1/videos/{video_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Vídeo excluído com sucesso"
    assert response.json()["data"]["success"] is True

    list_response = await client.get(
        "/api/v1/videos",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert list_response.status_code == 200
    assert list_response.json()["data"]["items"] == []

    summary_response = await client.get(
        f"/api/v1/summaries/{video_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert summary_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_video_returns_not_found_for_missing_video(client):
    token = await _register_and_get_token(client)

    response = await client.delete(
        "/api/v1/videos/missing-video",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Vídeo não encontrado"


@pytest.mark.asyncio
async def test_delete_video_returns_forbidden_for_another_users_video(client):
    owner_token = await _register_and_get_token(client)
    video_id = await _create_video(client, owner_token)

    intruder_response = await client.post(
        "/api/v1/auth/register",
        json={
            "name": "Other",
            "email": "other@example.com",
            "password": "Password123",
        },
    )
    intruder_token = intruder_response.json()["data"]["access_token"]

    response = await client.delete(
        f"/api/v1/videos/{video_id}",
        headers={"Authorization": f"Bearer {intruder_token}"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Você não tem permissão para excluir este vídeo"


@pytest.mark.asyncio
async def test_delete_video_returns_not_found_when_called_twice(client):
    token = await _register_and_get_token(client)
    video_id = await _create_video(client, token)

    first_response = await client.delete(
        f"/api/v1/videos/{video_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    second_response = await client.delete(
        f"/api/v1/videos/{video_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 404
    assert second_response.json()["detail"] == "Vídeo não encontrado"
