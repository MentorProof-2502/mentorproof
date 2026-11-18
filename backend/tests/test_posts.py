from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.security import create_access_token
from app.main import app
from app.repositories.catalog_repository import CategoryRecord, SkillRecord, catalog_repository
from app.repositories.post_repository import InMemoryPostRepository
from app.repositories.user_repository import UserRecord, user_repository
from app.services import post_service


@pytest.fixture
def post_api(monkeypatch):
    author = UserRecord(
        uuid4(), "member@example.com", "", "Участник", "user", "active", datetime.now(UTC)
    )
    category = CategoryRecord(uuid4(), "Программирование")
    other_category = CategoryRecord(uuid4(), "Математика")
    skill = SkillRecord(uuid4(), category.id, "Python")
    categories = {item.id: item for item in (category, other_category)}
    monkeypatch.setattr(post_service, "post_repository", InMemoryPostRepository())
    monkeypatch.setattr(
        catalog_repository, "get_category_by_id", AsyncMock(side_effect=categories.get)
    )
    monkeypatch.setattr(
        catalog_repository, "get_skill_by_id", AsyncMock(side_effect={skill.id: skill}.get)
    )
    monkeypatch.setattr(
        user_repository, "get_by_id", AsyncMock(side_effect={author.id: author}.get)
    )
    monkeypatch.setattr(user_repository, "get_by_ids", AsyncMock(return_value={author.id: author}))
    headers = {"Authorization": f"Bearer {create_access_token(author.id)}"}
    payload = {
        "categoryId": str(category.id),
        "skillId": str(skill.id),
        "title": "Python",
        "content": "Вопрос о проектах",
    }
    with TestClient(app) as client:
        yield client, headers, payload, author, other_category


def test_create_and_read_post(post_api):
    client, headers, payload, author, _ = post_api
    created = client.post("/api/v1/posts", json=payload, headers=headers)
    assert created.status_code == 201
    post = created.json()
    assert post["author"] == {"id": str(author.id), "displayName": "Участник", "avatarUrl": None}
    assert post["commentsCount"] == 0
    detail = client.get(f"/api/v1/posts/{post['id']}")
    assert detail.status_code == 200
    assert detail.json()["author"] == post["author"]
    assert detail.json()["category"]["id"] == payload["categoryId"]
    assert detail.json()["tags"][0]["id"] == payload["skillId"]
    assert client.get(f"/api/v1/posts/{uuid4()}").status_code == 404


@pytest.mark.parametrize(
    ("changes", "status", "code"),
    [
        ({"categoryId": str(uuid4())}, 404, "CATEGORY_NOT_FOUND"),
        ({"skillId": str(uuid4())}, 404, "SKILL_NOT_FOUND"),
        ({"title": " "}, 400, "VALIDATION_ERROR"),
        ({"title": "x" * 256}, 400, "VALIDATION_ERROR"),
        ({"content": ""}, 400, "VALIDATION_ERROR"),
    ],
)
def test_create_post_errors(post_api, changes, status, code):
    client, headers, payload, _, _ = post_api
    response = client.post("/api/v1/posts", json={**payload, **changes}, headers=headers)
    assert response.status_code == status
    assert response.json()["error"]["code"] == code


def test_create_post_requires_auth_and_matching_category(post_api):
    client, headers, payload, _, other_category = post_api
    assert client.post("/api/v1/posts", json=payload).status_code == 401
    response = client.post(
        "/api/v1/posts", json={**payload, "categoryId": str(other_category.id)}, headers=headers
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "SKILL_CATEGORY_MISMATCH"


def test_list_filters_and_pagination(post_api):
    client, headers, payload, author, other_category = post_api
    first = client.post("/api/v1/posts", json=payload, headers=headers).json()
    second = client.post(
        "/api/v1/posts",
        json={**payload, "title": "Дроби", "categoryId": str(other_category.id), "skillId": None},
        headers=headers,
    ).json()
    for params, expected in [
        ({"categoryId": payload["categoryId"]}, [first]),
        ({"skillId": payload["skillId"]}, [first]),
        ({"authorId": str(author.id)}, [second, first]),
        ({"authorId": str(uuid4())}, []),
        ({"search": "PYTHON"}, [first]),
    ]:
        response = client.get("/api/v1/posts", params=params)
        assert response.status_code == 200
        assert response.json()["items"] == expected

    user_repository.get_by_ids.reset_mock()
    counts = AsyncMock(return_value={})
    post_service.post_repository.count_comments_by_post_ids = counts
    response = client.get("/api/v1/posts")
    assert response.json()["items"] == [second, first]
    user_repository.get_by_ids.assert_awaited_once_with({author.id})
    assert counts.await_count == 1

    page = client.get("/api/v1/posts", params={"limit": 1}).json()
    assert page["items"] == [second]
    assert page["page"]["nextCursor"] == second["id"]
    rest = client.get("/api/v1/posts", params={"limit": 1, "cursor": second["id"]}).json()
    assert rest["items"] == [first]
    assert rest["page"]["nextCursor"] is None
    for cursor in (str(uuid4()), "invalid"):
        assert client.get("/api/v1/posts", params={"cursor": cursor}).status_code == 400
