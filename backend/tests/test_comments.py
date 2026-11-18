import asyncio
from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.security import create_access_token
from app.main import app
from app.repositories.comment_repository import InMemoryCommentRepository
from app.repositories.post_repository import InMemoryPostRepository
from app.repositories.user_repository import UserRecord, user_repository
from app.services import comment_service, post_service


def test_list_comments_preserves_deleted_ancestors_only_while_they_have_live_replies(
    monkeypatch,
):
    author = UserRecord(
        uuid4(), "member@example.com", "", "Участник", "user", "active", datetime.now(UTC)
    )
    posts = InMemoryPostRepository()
    comments = InMemoryCommentRepository()
    monkeypatch.setattr(comment_service, "post_repository", posts)
    monkeypatch.setattr(post_service, "post_repository", posts)
    monkeypatch.setattr(comment_service, "comment_repository", comments)
    monkeypatch.setattr("app.repositories.post_repository.comment_repository", comments)
    monkeypatch.setattr(user_repository, "get_by_id", AsyncMock(return_value=author))
    monkeypatch.setattr(user_repository, "get_by_ids", AsyncMock(return_value={author.id: author}))
    post = asyncio.run(posts.create(author.id, uuid4(), None, "Пост", "Текст"))
    url = f"/api/v1/posts/{post.id}/comments"
    headers = {"Authorization": f"Bearer {create_access_token(author.id)}"}

    with TestClient(app) as client:

        def add_comment(content, parent_id=None):
            response = client.post(
                url, headers=headers, json={"content": content, "parentId": parent_id}
            )
            assert response.status_code == 201
            return response.json()["id"]

        def delete_comment(comment_id):
            response = client.delete(f"/api/v1/comments/{comment_id}", headers=headers)
            assert response.status_code == 204

        parent_id = add_comment("Удалённый текст")
        middle_id = add_comment("Удалённый ответ", parent_id)
        reply_id = add_comment("Живой ответ", middle_id)
        leaf_id = add_comment("Удалённый без ответов")
        delete_comment(parent_id)
        delete_comment(middle_id)
        delete_comment(leaf_id)

        response = client.get(url)
        assert response.status_code == 200
        parent, middle, reply = response.json()["items"]
        for expected_id, item in [(parent_id, parent), (middle_id, middle)]:
            assert item["id"] == expected_id
            assert item["status"] == "deleted"
            assert item["author"] is None
            assert item["content"] is None
        assert middle["parentId"] == parent_id
        assert reply["id"] == reply_id
        assert reply["parentId"] == middle_id
        assert reply["status"] == "published"
        assert reply["author"]["id"] == str(author.id)
        assert reply["content"] == "Живой ответ"
        assert client.get("/api/v1/posts").json()["items"][0]["commentsCount"] == 1

        delete_comment(reply_id)
        assert client.get(url).json()["items"] == []
        assert client.get("/api/v1/posts").json()["items"][0]["commentsCount"] == 0
