from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.learning import Lesson, LessonProgress, LessonQuestion, Level, Topic


class LearningRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_levels(self) -> List[Level]:
        res = await self.db.execute(select(Level).order_by(Level.order_index.asc()))
        return list(res.scalars().all())

    async def get_level_by_code(self, code: str) -> Optional[Level]:
        res = await self.db.execute(select(Level).where(Level.code == code.upper()))
        return res.scalar_one_or_none()

    async def list_topics(self, level_code: Optional[str] = None, published_only: bool = True) -> List[Topic]:
        stmt = select(Topic).join(Level).order_by(Level.order_index.asc(), Topic.order_index.asc())
        if published_only:
            stmt = stmt.where(Topic.is_published.is_(True))
        if level_code:
            stmt = stmt.where(Level.code == level_code.upper())
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_topic(self, topic_id: int) -> Optional[Topic]:
        res = await self.db.execute(select(Topic).where(Topic.id == topic_id))
        return res.scalar_one_or_none()

    async def list_lessons_by_topic(self, topic_id: int, published_only: bool = True) -> List[Lesson]:
        stmt = select(Lesson).where(Lesson.topic_id == topic_id).order_by(Lesson.order_index.asc())
        if published_only:
            stmt = stmt.where(Lesson.is_published.is_(True))
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def list_all_published_lessons(self) -> List[Lesson]:
        stmt = (
            select(Lesson)
            .join(Topic)
            .join(Level)
            .where(Lesson.is_published.is_(True), Topic.is_published.is_(True))
            .order_by(Level.order_index.asc(), Topic.order_index.asc(), Lesson.order_index.asc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_lesson(self, lesson_id: int) -> Optional[Lesson]:
        res = await self.db.execute(select(Lesson).where(Lesson.id == lesson_id))
        return res.scalar_one_or_none()

    async def list_lesson_questions(self, lesson_id: int) -> List[LessonQuestion]:
        res = await self.db.execute(
            select(LessonQuestion)
            .where(LessonQuestion.lesson_id == lesson_id)
            .order_by(LessonQuestion.skill_type.asc(), LessonQuestion.order_index.asc())
        )
        return list(res.scalars().all())

    async def get_user_lesson_progress_map(self, user_id: int) -> dict[int, LessonProgress]:
        res = await self.db.execute(
            select(LessonProgress).where(LessonProgress.user_id == user_id)
        )
        return {lp.lesson_id: lp for lp in res.scalars().all()}

    async def get_lesson_progress(self, user_id: int, lesson_id: int) -> Optional[LessonProgress]:
        res = await self.db.execute(
            select(LessonProgress).where(
                LessonProgress.user_id == user_id,
                LessonProgress.lesson_id == lesson_id,
            )
        )
        return res.scalar_one_or_none()
