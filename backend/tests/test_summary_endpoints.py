import pytest


async def _create_video(client):
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "name": "Aline",
            "email": "aline@example.com",
            "password": "Password123",
        },
    )
    token = register_response.json()["data"]["access_token"]
    video_response = await client.post(
        "/api/v1/videos",
        headers={"Authorization": f"Bearer {token}"},
        json={"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
    )
    return token, video_response.json()["data"]["id"]


@pytest.mark.asyncio
async def test_get_summary_by_video_id(client):
    token, video_id = await _create_video(client)

    response = await client.get(
        f"/api/v1/summaries/{video_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["video_id"] == video_id
    assert payload["cornell_questions"]
    assert payload["cornell_notes"]


@pytest.mark.asyncio
async def test_get_summary_returns_not_found_for_unknown_video(client):
    token, _ = await _create_video(client)

    response = await client.get(
        "/api/v1/summaries/unknown-video-id",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404
