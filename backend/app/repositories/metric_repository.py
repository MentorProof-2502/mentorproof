"""PostgreSQL-репозиторий для метрик репутации (Hard/Soft Skills, Karma)."""

from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.database import AsyncSessionLocal
from app.models.metric_event import MetricEvent
from app.models.review import Review
from app.models.review_score import ReviewScore
from app.models.session import Session
from app.models.skill_tag import SkillTag
from app.models.user_metric import UserMetric
from app.models.user_skill_metric import UserSkillMetric


class PostgresMetricRepository:
    """Операции чтения, агрегации и обновления метрик репутации."""

    async def record_karma_event(
        self,
        *,
        user_id: UUID,
        event_type: str,
        points: int,
        source_type: str,
        source_id: UUID,
        idempotency_key: str,
    ) -> bool:
        """Идемпотентно записывает событие Karma и увеличивает global_karma в одной транзакции."""
        insert_event = (
            pg_insert(MetricEvent)
            .values(
                user_id=user_id,
                metric_type="KARMA",
                skill_tag_id=None,
                event_type=event_type,
                points=points,
                source_type=source_type,
                source_id=source_id,
                idempotency_key=idempotency_key,
            )
            .on_conflict_do_nothing(
                index_elements=[MetricEvent.idempotency_key],
                index_where=MetricEvent.idempotency_key.is_not(None),
            )
            .returning(MetricEvent.id)
        )

        upsert_metric = (
            pg_insert(UserMetric)
            .values(user_id=user_id, global_karma=points)
            .on_conflict_do_update(
                index_elements=[UserMetric.user_id],
                set_={
                    "global_karma": UserMetric.global_karma + points,
                    "updated_at": func.now(),
                },
            )
        )

        async with AsyncSessionLocal() as session:
            event_id = await session.scalar(insert_event)
            if event_id is None:
                return False
            await session.execute(upsert_metric)
            await session.commit()
        return True

    async def recalculate_hard_skill(
        self,
        user_id: UUID,
        skill_tag_id: UUID,
    ) -> UserSkillMetric:
        """Пересчитывает и сохраняет Hard Skills пользователя по конкретному навыку."""
        sessions_query = select(
            func.count(Session.id),
            func.count(func.distinct(Session.student_id)),
        ).where(
            Session.mentor_id == user_id,
            Session.skill_tag_id == skill_tag_id,
            Session.status == "completed",
        )

        reviews_query = (
            select(func.count(func.distinct(Review.id)))
            .select_from(Review)
            .join(Session, Session.id == Review.session_id)
            .where(
                Session.mentor_id == user_id,
                Session.skill_tag_id == skill_tag_id,
                Session.status == "completed",
                Review.status == "published",
            )
        )

        scores_query = (
            select(func.avg(ReviewScore.value))
            .select_from(ReviewScore)
            .join(Review, Review.id == ReviewScore.review_id)
            .join(Session, Session.id == Review.session_id)
            .where(
                Session.mentor_id == user_id,
                Session.skill_tag_id == skill_tag_id,
                Session.status == "completed",
                Review.status == "published",
                ReviewScore.criterion_code.in_(("knowledge", "effectiveness")),
            )
        )

        async with AsyncSessionLocal() as session:
            sessions_row = (await session.execute(sessions_query)).one()
            completed_sessions_count = int(sessions_row[0] or 0)
            unique_students_count = int(sessions_row[1] or 0)

            review_count = int((await session.scalar(reviews_query)) or 0)
            avg_score_raw = await session.scalar(scores_query)
            hard_skill_score = (
                Decimal(f"{float(avg_score_raw):.2f}")
                if avg_score_raw is not None and review_count > 0
                else None
            )

            upsert_stmt = (
                pg_insert(UserSkillMetric)
                .values(
                    user_id=user_id,
                    skill_tag_id=skill_tag_id,
                    hard_skill_score=hard_skill_score,
                    completed_sessions_count=completed_sessions_count,
                    review_count=review_count,
                    unique_students_count=unique_students_count,
                )
                .on_conflict_do_update(
                    index_elements=[UserSkillMetric.user_id, UserSkillMetric.skill_tag_id],
                    set_={
                        "hard_skill_score": hard_skill_score,
                        "completed_sessions_count": completed_sessions_count,
                        "review_count": review_count,
                        "unique_students_count": unique_students_count,
                        "updated_at": func.now(),
                    },
                )
                .returning(UserSkillMetric)
            )
            metric = (await session.scalars(upsert_stmt)).one()
            await session.commit()
        return metric

    async def recalculate_soft_skill(self, user_id: UUID) -> UserMetric:
        """Пересчитывает и сохраняет общий показатель Soft Skills пользователя."""
        scores_query = (
            select(func.avg(ReviewScore.value))
            .select_from(ReviewScore)
            .join(Review, Review.id == ReviewScore.review_id)
            .join(Session, Session.id == Review.session_id)
            .where(
                Session.mentor_id == user_id,
                Session.status == "completed",
                Review.status == "published",
                ReviewScore.criterion_code == "communication",
            )
        )

        async with AsyncSessionLocal() as session:
            avg_comm = await session.scalar(scores_query)
            soft_skill_score = Decimal(f"{float(avg_comm):.2f}") if avg_comm is not None else None

            upsert_stmt = (
                pg_insert(UserMetric)
                .values(
                    user_id=user_id,
                    soft_skill_score=soft_skill_score,
                    global_karma=0,
                )
                .on_conflict_do_update(
                    index_elements=[UserMetric.user_id],
                    set_={
                        "soft_skill_score": soft_skill_score,
                        "updated_at": func.now(),
                    },
                )
                .returning(UserMetric)
            )
            metric = (await session.scalars(upsert_stmt)).one()
            await session.commit()
        return metric

    async def get_user_metric(self, user_id: UUID) -> UserMetric | None:
        """Возвращает общие показатели пользователя (Soft Skills и Karma)."""
        async with AsyncSessionLocal() as session:
            return await session.get(UserMetric, user_id)

    async def list_user_skill_metrics(self, user_id: UUID) -> list[tuple[UserSkillMetric, str]]:
        """Возвращает список метрик навыков пользователя вместе с названием навыка."""
        query = (
            select(UserSkillMetric, SkillTag.name)
            .join(SkillTag, SkillTag.id == UserSkillMetric.skill_tag_id)
            .where(UserSkillMetric.user_id == user_id)
            .order_by(UserSkillMetric.completed_sessions_count.desc(), SkillTag.name.asc())
        )
        async with AsyncSessionLocal() as session:
            rows = (await session.execute(query)).all()
        return [(metric, skill_name) for metric, skill_name in rows]

    async def get_user_skill_metric(
        self,
        user_id: UUID,
        skill_tag_id: UUID,
    ) -> tuple[UserSkillMetric, str] | None:
        """Возвращает метрику конкретного навыка пользователя и его название."""
        query = (
            select(UserSkillMetric, SkillTag.name)
            .join(SkillTag, SkillTag.id == UserSkillMetric.skill_tag_id)
            .where(
                UserSkillMetric.user_id == user_id,
                UserSkillMetric.skill_tag_id == skill_tag_id,
            )
        )
        async with AsyncSessionLocal() as session:
            row = (await session.execute(query)).one_or_none()
        if row is None:
            return None
        return row[0], row[1]

    async def get_session_review_totals(self, user_id: UUID) -> tuple[int, int]:
        """Возвращает общее число завершённых сессий ментора и опубликованных отзывов."""
        sessions_query = select(func.count(Session.id)).where(
            Session.mentor_id == user_id,
            Session.status == "completed",
        )
        reviews_query = (
            select(func.count(Review.id))
            .select_from(Review)
            .join(Session, Session.id == Review.session_id)
            .where(
                Session.mentor_id == user_id,
                Session.status == "completed",
                Review.status == "published",
            )
        )
        async with AsyncSessionLocal() as session:
            completed_sessions = int((await session.scalar(sessions_query)) or 0)
            reviews_count = int((await session.scalar(reviews_query)) or 0)
        return completed_sessions, reviews_count


metric_repository = PostgresMetricRepository()
