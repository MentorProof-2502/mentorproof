import asyncio
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from sqlalchemy import update

from app.core.database import AsyncSessionLocal
from app.core.security import create_access_token
from app.models import Category, ExpertVerification, SkillTag, User
from app.repositories.user_repository import user_repository

QUEUE = "/api/v1/expert/verifications"
APPLICATION = {"comment": "Примеры проектов"}
APPROVAL = {"decision": "verified", "comment": "Проверил проекты"}


@pytest.fixture
def verification_users(client):
    async def seed():
        users = {
            role: await user_repository.create(f"{role}@example.com", "unused", role)
            for role in ("user", "expert", "admin")
        }
        skill = SkillTag(category=Category(name="Разработка"), name="Python")
        async with AsyncSessionLocal() as db:
            for role in ("expert", "admin"):
                await db.execute(update(User).where(User.id == users[role].id).values(role=role))
            db.add(skill)
            await db.commit()
        return {role: user.id for role, user in users.items()}, skill.id

    users, skill_id = asyncio.run(seed())
    headers = {
        role: {"Authorization": f"Bearer {create_access_token(user_id)}"}
        for role, user_id in users.items()
    }
    return users, headers, f"/api/v1/skills/{skill_id}/verifications"


def test_application_permissions_queue_and_profile(client, verification_users):
    users, headers, application = verification_users
    public_path = f"/api/v1/users/{users['user']}"
    assert client.post(application, json=APPLICATION).status_code == 401
    assert client.get(QUEUE).status_code == 401
    assert client.get(QUEUE, headers=headers["user"]).status_code == 403
    created = client.post(application, headers=headers["user"], json=APPLICATION)
    assert created.status_code == 201
    assert created.json()["status"] == "pending"
    assert client.post(application, headers=headers["user"], json=APPLICATION).status_code == 409
    assert client.get(f"{public_path}/verifications").json()["items"] == []

    saved = created.json()
    resolve = f"{QUEUE}/{saved['id']}/resolve"
    assert client.post(resolve, headers=headers["user"], json=APPROVAL).status_code == 403
    fulfilled = client.post(resolve, headers=headers["admin"], json=APPROVAL)
    assert fulfilled.status_code == 200
    assert fulfilled.json()["expertId"] == str(users["admin"])
    assert fulfilled.json()["status"] == "verified"
    assert client.post(resolve, headers=headers["expert"], json=APPROVAL).status_code == 409
    assert client.post(application, headers=headers["user"], json=APPLICATION).status_code == 409
    assert client.get(QUEUE, headers=headers["expert"]).json()["items"] == []
    reviewed = client.get(QUEUE, headers=headers["expert"], params={"status": "verified"})
    assert reviewed.status_code == 200
    (item,) = reviewed.json()["items"]
    assert item["comment"] == APPLICATION["comment"]
    assert item["decisionComment"] == APPROVAL["comment"]

    public = client.get(f"{public_path}/verifications")
    assert public.status_code == 200
    (skill,) = public.json()["items"]
    assert skill["skillId"] == saved["skillId"]
    assert skill["status"] == "verified"
    assert "comment" not in skill and "decisionComment" not in skill
    metrics = client.get(f"{public_path}/metrics")
    assert metrics.status_code == 200
    (hard_skill,) = metrics.json()["hardSkills"]
    assert hard_skill["skillId"] == saved["skillId"]
    assert hard_skill["isExpertVerified"] is True
    assert hard_skill["averageScore"] is None


def test_self_review_rejection_and_queue_pagination(client, verification_users):
    _, headers, application = verification_users
    first = client.post(application, headers=headers["expert"], json=APPLICATION)
    second = client.post(application, headers=headers["user"], json=APPLICATION)
    assert first.status_code == second.status_code == 201
    first_id = first.json()["id"]
    first_page = client.get(QUEUE, headers=headers["expert"], params={"limit": 1}).json()
    assert [item["id"] for item in first_page["items"]] == [first_id]
    assert first_page["page"]["nextCursor"] == first_id
    next_page = client.get(
        QUEUE, headers=headers["expert"], params={"limit": 1, "cursor": first_id}
    ).json()
    assert [item["id"] for item in next_page["items"]] == [second.json()["id"]]
    assert next_page["page"]["nextCursor"] is None
    path = f"{QUEUE}/{first_id}/resolve"
    assert client.post(path, headers=headers["expert"], json=APPROVAL).status_code == 403
    rejection = client.post(
        path, headers=headers["admin"], json={"decision": "rejected", "comment": "Мало данных"}
    )
    assert rejection.status_code == 200 and rejection.json()["status"] == "rejected"
    assert client.post(application, headers=headers["expert"], json=APPLICATION).status_code == 201


def test_expired_verifications_can_be_renewed(client, verification_users):
    users, headers, application = verification_users
    saved = client.post(application, headers=headers["user"], json=APPLICATION)
    assert saved.status_code == 201
    item_id = saved.json()["id"]
    path = f"{QUEUE}/{item_id}/resolve"
    past = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    future = (datetime.now(UTC) + timedelta(days=1)).isoformat()
    assert (
        client.post(
            path, headers=headers["expert"], json={**APPROVAL, "expiresAt": past}
        ).status_code
        == 422
    )
    approved = client.post(path, headers=headers["expert"], json={**APPROVAL, "expiresAt": future})
    assert approved.status_code == 200
    assert datetime.fromisoformat(approved.json()["expiresAt"]) == datetime.fromisoformat(future)

    async def expire():
        now = datetime.now(UTC)
        async with AsyncSessionLocal() as db:
            await db.execute(
                update(ExpertVerification)
                .where(ExpertVerification.id == UUID(item_id))
                .values(verified_at=now - timedelta(days=2), expires_at=now - timedelta(days=1))
            )
            await db.commit()

    asyncio.run(expire())
    url = f"/api/v1/users/{users['user']}/verifications"
    assert client.get(url).json()["items"] == []
    assert client.post(application, headers=headers["user"], json=APPLICATION).status_code == 201


def test_concurrent_duplicate_submissions_create_one_application(client, verification_users):
    _, headers, application = verification_users
    unknown = f"/api/v1/skills/{uuid4()}/verifications"
    assert client.post(unknown, headers=headers["user"], json=APPLICATION).status_code == 404

    def submit(_):
        return client.post(application, headers=headers["user"], json=APPLICATION).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(submit, range(2))) == [201, 409]
