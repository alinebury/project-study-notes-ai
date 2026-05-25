import pytest


@pytest.mark.asyncio
async def test_register_creates_user_and_returns_token(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "name": "Aline",
            "email": "aline@example.com",
            "password": "Password123",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["data"]["user"]["email"] == "aline@example.com"
    assert payload["data"]["access_token"]


@pytest.mark.asyncio
async def test_login_rejects_invalid_credentials(client):
    await client.post(
        "/api/v1/auth/register",
        json={
            "name": "Aline",
            "email": "aline@example.com",
            "password": "Password123",
        },
    )

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "aline@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Credenciais inválidas"
