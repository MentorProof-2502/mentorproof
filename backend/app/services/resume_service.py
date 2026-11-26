"""Управление резюме и сбор платформенных показателей."""

from uuid import UUID

from sqlalchemy import func, or_, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.models import CandidateResume, ExpertVerification, Session, SkillTag
from app.schemas.resume import ResumeResponse, ResumeStatus, ResumeWrite
from app.services import metric_service


async def get_resume(db: AsyncSession, user_id: UUID, viewer_id: UUID | None) -> ResumeResponse:
    query = select(CandidateResume).where(CandidateResume.user_id == user_id)
    if viewer_id != user_id:
        query = query.where(
            CandidateResume.status == "published", CandidateResume.visibility == "public"
        )
    resume = await db.scalar(query)
    if resume is None:
        raise AppError(404, "RESUME_NOT_FOUND", "Резюме не найдено")
    return await _format_resume(db, resume)


async def save_resume(
    db: AsyncSession, user_id: UUID, data: ResumeWrite, *, partial: bool
) -> ResumeResponse:
    fields = data.model_dump(exclude_unset=partial)
    statement = (
        insert(CandidateResume)
        .values(user_id=user_id, **fields)
        .on_conflict_do_update(
            index_elements=[CandidateResume.user_id],
            set_={**fields, "updated_at": func.now()},
        )
        .returning(CandidateResume)
    )
    resume = (await db.scalars(statement)).one()
    response = await _format_resume(db, resume)
    await db.commit()
    return response


async def set_status(db: AsyncSession, user_id: UUID, status: ResumeStatus) -> ResumeResponse:
    statement = (
        update(CandidateResume)
        .where(CandidateResume.user_id == user_id)
        .values(status=status, updated_at=func.now())
        .returning(CandidateResume)
    )
    resume = await db.scalar(statement)
    if resume is None:
        raise AppError(404, "RESUME_NOT_FOUND", "Резюме не найдено")
    response = await _format_resume(db, resume)
    await db.commit()
    return response


async def _format_resume(db: AsyncSession, resume: CandidateResume) -> ResumeResponse:
    user_id = resume.user_id
    metrics = await metric_service.get_user_metrics(user_id)
    session_counts = await db.execute(
        select(func.count(Session.id), func.count(Session.student_id.distinct())).where(
            Session.mentor_id == user_id, Session.status == "completed"
        )
    )
    completed_count, unique_learners = session_counts.one()
    verifications = await db.execute(
        select(SkillTag.id, SkillTag.name)
        .join(ExpertVerification, ExpertVerification.skill_tag_id == SkillTag.id)
        .where(
            ExpertVerification.user_id == user_id,
            ExpertVerification.status == "verified",
            ExpertVerification.verified_at <= func.now(),
            or_(
                ExpertVerification.expires_at.is_(None), ExpertVerification.expires_at > func.now()
            ),
        )
        .distinct()
    )
    verified_skills = dict(verifications.all())
    hard_skills = {
        skill["skillId"]: {
            **skill,
            "verified": skill["skillId"] in verified_skills,
        }
        for skill in metrics["hardSkills"]
    }
    for skill_id, skill_name in verified_skills.items():
        hard_skills.setdefault(
            skill_id,
            {
                "skillId": skill_id,
                "skillName": skill_name,
                "averageScore": None,
                "completedSessionsCount": 0,
                "reviewsCount": 0,
                "verified": True,
            },
        )

    return ResumeResponse.model_validate(
        {
            "id": resume.id,
            "user_id": user_id,
            "professional_title": resume.professional_title,
            "summary": resume.summary,
            "experience_description": resume.experience_description,
            "education": resume.education,
            "portfolio_url": resume.portfolio_url,
            "other_links": resume.other_links,
            "job_preferences": resume.job_preferences,
            "status": resume.status,
            "visibility": resume.visibility,
            "platformMetrics": {
                "softSkillsScore": metrics["softSkills"]["value"],
                "karma": metrics["karma"],
                "totalCompletedSessions": completed_count,
                "uniqueLearnersCount": unique_learners,
                "hardSkills": sorted(
                    hard_skills.values(),
                    key=lambda skill: (skill["skillName"].casefold(), skill["skillId"]),
                ),
            },
            "updated_at": resume.updated_at,
        }
    )
