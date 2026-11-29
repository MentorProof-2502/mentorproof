"""PostgreSQL-репозиторий отзывов."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.review import Review
from app.models.review_score import ReviewScore
from app.models.session import Session


class PostgresReviewRepository:
    """Операции с отзывами и оценками."""

    async def get_session(
        self,
        session_id: UUID,
        db: AsyncSession,
    ) -> Session | None:
        return await db.get(Session, session_id)

    async def get_by_session_id(
        self,
        session_id: UUID,
        db: AsyncSession,
    ) -> Review | None:
        query = (
            select(Review)
            .options(selectinload(Review.scores))
            .where(Review.session_id == session_id)
        )
        return await db.scalar(query)

    async def get_by_id(
        self,
        review_id: UUID,
        db: AsyncSession,
    ) -> Review | None:
        query = select(Review).options(selectinload(Review.scores)).where(Review.id == review_id)
        return await db.scalar(query)

    async def list_by_reviewee_id(
        self,
        user_id: UUID,
        db: AsyncSession,
    ) -> list[Review]:
        query = (
            select(Review)
            .options(selectinload(Review.scores), selectinload(Review.session))
            .where(
                Review.reviewee_id == user_id,
                Review.status == "published",
            )
            .order_by(Review.created_at.desc(), Review.id.desc())
        )
        return list(await db.scalars(query))

    async def create(
        self,
        *,
        session_id: UUID,
        reviewer_id: UUID,
        reviewee_id: UUID,
        comment: str | None,
        scores: dict[str, int],
        db: AsyncSession,
    ) -> Review:
        review = Review(
            session_id=session_id,
            reviewer_id=reviewer_id,
            reviewee_id=reviewee_id,
            comment=comment,
            scores=[
                ReviewScore(
                    criterion_code=criterion,
                    value=value,
                )
                for criterion, value in scores.items()
            ],
        )
        db.add(review)
        await db.flush()
        return review


review_repository = PostgresReviewRepository()
