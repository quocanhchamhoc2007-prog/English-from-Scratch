from datetime import date
from typing import List, Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.vocabulary import UserVocabProgress, Vocabulary


class VocabularyRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_vocabularies(
        self,
        topic_id: Optional[int] = None,
        lesson_id: Optional[int] = None,
        search: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Vocabulary]:
        stmt = select(Vocabulary).order_by(Vocabulary.id.asc())
        if topic_id is not None:
            stmt = stmt.where(Vocabulary.topic_id == topic_id)
        if lesson_id is not None:
            stmt = stmt.where(Vocabulary.lesson_id == lesson_id)
        if search:
            pattern = f"%{search.strip().lower()}%"
            stmt = stmt.where(
                or_(
                    func.lower(Vocabulary.word).like(pattern),
                    func.lower(Vocabulary.meaning_vi).like(pattern),
                )
            )
        stmt = stmt.limit(limit).offset(offset)
        res = await self.db.execute(stmt)
        return list(res.scalars().unique().all())

    async def get_vocabulary(self, vocab_id: int) -> Optional[Vocabulary]:
        res = await self.db.execute(select(Vocabulary).where(Vocabulary.id == vocab_id))
        return res.scalar_one_or_none()

    async def get_user_progress(self, user_id: int, vocab_id: int) -> Optional[UserVocabProgress]:
        res = await self.db.execute(
            select(UserVocabProgress).where(
                UserVocabProgress.user_id == user_id,
                UserVocabProgress.vocabulary_id == vocab_id,
            )
        )
        return res.scalar_one_or_none()

    async def get_user_progress_map(self, user_id: int) -> dict[int, UserVocabProgress]:
        res = await self.db.execute(
            select(UserVocabProgress).where(UserVocabProgress.user_id == user_id)
        )
        return {p.vocabulary_id: p for p in res.scalars().all()}

    async def get_due_reviews(self, user_id: int, today: date, limit: int = 10) -> List[UserVocabProgress]:
        res = await self.db.execute(
            select(UserVocabProgress)
            .where(
                UserVocabProgress.user_id == user_id,
                or_(
                    UserVocabProgress.next_review_date <= today,
                    UserVocabProgress.is_known.is_(False),
                ),
            )
            .order_by(UserVocabProgress.wrong_count.desc(), UserVocabProgress.next_review_date.asc())
            .limit(limit)
        )
        return list(res.scalars().unique().all())

    async def get_unknown_or_wrong_vocabs(self, user_id: int, limit: int = 20) -> List[UserVocabProgress]:
        res = await self.db.execute(
            select(UserVocabProgress)
            .where(
                UserVocabProgress.user_id == user_id,
                or_(
                    UserVocabProgress.is_known.is_(False),
                    UserVocabProgress.wrong_count > 0,
                ),
            )
            .order_by(UserVocabProgress.wrong_count.desc(), UserVocabProgress.last_reviewed_at.desc())
            .limit(limit)
        )
        return list(res.scalars().unique().all())
