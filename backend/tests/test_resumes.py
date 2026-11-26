import asyncio
from datetime import UTC, datetime, timedelta

import pytest

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.security import create_access_token
from app.models import Category, ExpertVerification, Review, Session, SkillTag, UserMetric
from app.models import UserSkillMetric
from app.repositories.user_repository import user_repository

MY_RESUME = "/api/v1/users/me/resume"


@pytest.fixture
def resume_users(client):
    async def create_users():
        return [
            await user_repository.create(f"{name}@example.com", "unused", name)
            for name in ("candidate", "learner", "expert")
        ]

    users = asyncio.run(create_users())
    headers = [{"Authorization": f"Bearer {create_access_token(user.id)}"} for user in users]
    return users, headers


def test_resume_visibility_and_lifecycle(client, resume_users):
    (candidate, _, _), (owner, visitor, _) = resume_users
    public_path = f"/api/v1/users/{candidate.id}/resume"
    assert client.get(MY_RESUME).status_code == 401
    assert client.post(f"{MY_RESUME}/publish", headers=owner).status_code == 404
    response = client.patch(
        MY_RESUME, headers=owner, json={"professionalTitle": "Backend Developer"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "draft"
    assert response.json()["visibility"] == "private"
    assert client.get(public_path).status_code == 404
    assert client.get(public_path, headers=owner).json() == response.json()
    published = client.post(f"{MY_RESUME}/publish", headers=owner)
    assert published.json()["status"] == "published"
    assert client.get(public_path, headers=visitor).status_code == 404
    assert client.get(MY_RESUME, headers=visitor).status_code == 404
    assert client.patch(MY_RESUME, headers=owner, json={"visibility": "public"}).status_code == 200
    public = client.get(public_path)
    assert public.status_code == 200
    assert public.json()["platformMetrics"] == {
        "softSkillsScore": None,
        "karma": 0,
        "totalCompletedSessions": 0,
        "uniqueLearnersCount": 0,
        "hardSkills": [],
    }
    assert public.headers["Cache-Control"] == "private, no-store"
    hidden = client.post(f"{MY_RESUME}/hide", headers=owner)
    assert hidden.json()["status"] == "hidden"
    assert client.get(public_path, headers=visitor).status_code == 404
    assert client.get(MY_RESUME, headers=owner).json() == hidden.json()
    assert client.post(f"{MY_RESUME}/publish", headers=owner).status_code == 200
    assert client.get(public_path).status_code == 200


def test_put_replaces_fields_while_patch_preserves_omitted_values(client, resume_users):
    _, (owner, _, _) = resume_users
    payload = {
        "professionalTitle": "Backend Developer",
        "summary": "FastAPI и SQL",
        "experienceDescription": "REST API",
        "education": "Информатика",
        "portfolioUrl": "https://example.com",
        "otherLinks": ["https://example.com/projects"],
        "jobPreferences": "Удалённо",
        "visibility": "public",
    }
    saved = client.put(MY_RESUME, headers=owner, json=payload)
    assert saved.status_code == 200
    before = saved.json()
    assert {field: before[field] for field in payload} == payload
    patch = client.patch(MY_RESUME, headers=owner, json={"otherLinks": None})
    assert patch.status_code == 200
    assert patch.json()["otherLinks"] is None
    assert patch.json()["summary"] == payload["summary"]
    assert patch.json()["id"] == before["id"]

    for method in (client.put, client.patch):
        for invalid in (
            {"platformMetrics": {"karma": 1000}},
            {"status": "published"},
            {"userId": str(before["userId"])},
            {"portfolioUrl": "javascript:alert(1)"},
            {"visibility": "everyone"},
        ):
            response = method(MY_RESUME, headers=owner, json=invalid)
            assert response.status_code == 400
    replaced = client.put(MY_RESUME, headers=owner, json={"summary": "Новая версия"})
    assert replaced.status_code == 200
    assert replaced.json()["professionalTitle"] is None
    assert replaced.json()["visibility"] == "private"
    assert replaced.json()["id"] == before["id"]


def test_platform_metrics_include_active_verifications_and_distinct_learners(client, resume_users):
    (candidate, learner, expert), (owner, _, _) = resume_users

    async def seed_metrics():
        async with AsyncSessionLocal() as db:
            category = Category(name="Разработка")
            sql = SkillTag(category=category, name="SQL")
            python = SkillTag(category=category, name="Python")
            expired = SkillTag(category=category, name="Expired")
            db.add_all([sql, python, expired])
            await db.flush()

            published_lessons = [
                Session(
                    mentor_id=candidate.id,
                    student_id=learner.id,
                    skill_tag_id=sql.id,
                    topic="SQL",
                    status="completed",
                )
                for _ in range(max(settings.MIN_REVIEWS_FOR_SCORE, 2))
            ]
            disputed = Session(
                mentor_id=candidate.id,
                student_id=expert.id,
                skill_tag_id=sql.id,
                topic="SQL",
                status="under_review",
            )
            db.add_all([*published_lessons, disputed])
            db.add_all(
                Review(session=lesson, reviewer_id=learner.id, reviewee_id=candidate.id)
                for lesson in published_lessons
            )
            db.add(UserMetric(user_id=candidate.id, global_karma=25, soft_skill_score=4.5))
            db.add(
                UserSkillMetric(
                    user_id=candidate.id,
                    skill_tag_id=sql.id,
                    hard_skill_score=4.75,
                    completed_sessions_count=len(published_lessons),
                    unique_students_count=1,
                    review_count=len(published_lessons),
                )
            )
            now = datetime.now(UTC)
            for skill, expires_at in ((python, None), (expired, now - timedelta(days=1))):
                db.add(
                    ExpertVerification(
                        user_id=candidate.id,
                        skill_tag_id=skill.id,
                        expert_id=expert.id,
                        status="verified",
                        verified_at=now - timedelta(days=2),
                        expires_at=expires_at,
                    )
                )
            await db.commit()
            return len(published_lessons)

    created = client.put(MY_RESUME, headers=owner, json={"professionalTitle": "Backend"})
    assert created.status_code == 200
    completed_count = asyncio.run(seed_metrics())
    response = client.get(MY_RESUME, headers=owner)
    assert response.status_code == 200
    metrics = response.json()["platformMetrics"]
    assert metrics["karma"] == 25
    assert metrics["softSkillsScore"] == 4.5
    assert metrics["totalCompletedSessions"] == completed_count
    assert metrics["uniqueLearnersCount"] == 1
    hard_skills = {skill["skillName"]: skill for skill in metrics["hardSkills"]}
    assert set(hard_skills) == {"Python", "SQL"}
    assert hard_skills["Python"]["verified"] is True
    assert hard_skills["Python"]["averageScore"] is None
    assert hard_skills["SQL"]["verified"] is False
    assert hard_skills["SQL"]["averageScore"] == 4.75
    assert hard_skills["SQL"]["reviewsCount"] == completed_count
