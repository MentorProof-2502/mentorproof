import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.repositories.user_repository import user_repository


client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_user_repository():
    user_repository._by_email.clear()
    user_repository._by_id.clear()

    yield

    user_repository._by_email.clear()
    user_repository._by_id.clear()


def test_register_success():
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "tester@example.com",
            "password": "StrongPass123",
            "displayName": "Test User",
            "acceptedTerms": True,
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert "user" in data
    assert data["user"]["email"] == "tester@example.com"
    assert data["user"]["displayName"] == "Test User"
    assert "password" not in data["user"]
    assert "password_hash" not in data["user"]


def test_register_duplicate_email():
    user_data = {
        "email": "tester@example.com",
        "password": "StrongPass123",
        "displayName": "Test User",
        "acceptedTerms": True,
    }

    first_response = client.post(
        "/api/v1/auth/register",
        json=user_data,
    )

    second_response = client.post(
        "/api/v1/auth/register",
        json=user_data,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["error"]["code"] == "EMAIL_ALREADY_EXISTS"


def test_login_success():
    user_data = {
        "email": "login@example.com",
        "password": "StrongPass123",
        "displayName": "Login User",
        "acceptedTerms": True,
    }

    client.post(
        "/api/v1/auth/register",
        json=user_data,
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"],
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "accessToken" in data
    assert "refreshToken" in data
    assert data["tokenType"] == "Bearer"
    assert data["expiresIn"] == 900
    assert data["user"]["displayName"] == "Login User"


def test_login_wrong_password():
    user_data = {
        "email": "wrongpass@example.com",
        "password": "StrongPass123",
        "displayName": "Test User",
        "acceptedTerms": True,
    }

    # Сначала регистрируем пользователя
    client.post(
        "/api/v1/auth/register",
        json=user_data,
    )

    # Затем пытаемся войти с неправильным паролем
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": "WrongPassword123",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_get_me_without_token():
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"


def test_get_me_success():
    user_data = {
        "email": "me@example.com",
        "password": "StrongPass123",
        "displayName": "My Test User",
        "acceptedTerms": True,
    }

    # Регистрируем пользователя
    client.post("/api/v1/auth/register", json=user_data)

    # Получаем токен
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"],
        },
    )

    access_token = login_response.json()["accessToken"]

    # Запрашиваем данные текущего пользователя
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["displayName"] == "My Test User"
    assert "password" not in data
    assert "password_hash" not in data


def test_refresh_success():
    user_data = {
        "email": "refresh@example.com",
        "password": "StrongPass123",
        "displayName": "Refresh User",
        "acceptedTerms": True,
    }

    client.post("/api/v1/auth/register", json=user_data)

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"],
        },
    )

    refresh_token = login_response.json()["refreshToken"]

    response = client.post(
        "/api/v1/auth/refresh",
        json={"refreshToken": refresh_token},
    )

    assert response.status_code == 200

    data = response.json()
    assert "accessToken" in data
    assert "refreshToken" in data
    assert data["tokenType"] == "Bearer"
    assert data["expiresIn"] == 900


def test_refresh_invalid_token():
    response = client.post(
        "/api/v1/auth/refresh",
        json={"refreshToken": "invalid-token"},
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_TOKEN"


def test_logout_success():
    response = client.post(
        "/api/v1/auth/logout",
        json={},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Успешный выход из системы"
