from datetime import date
from typing import List, Optional

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.gamification import (
    DailyActivity,
    QuizResult,
    SpeedMatchSession,
    UserAchievement,
)
from app.models.mascot import Mascot, MascotItem, UserMascotItem


class GamificationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_mascots(self) -> List[Mascot]:
        res = await self.db.execute(select(Mascot).order_by(Mascot.id.asc()))
        return list(res.scalars().all())

    async def get_mascot(self, mascot_id: int) -> Optional[Mascot]:
        res = await self.db.execute(select(Mascot).where(Mascot.id == mascot_id))
        return res.scalar_one_or_none()

    async def list_mascot_items(self) -> List[MascotItem]:
        res = await self.db.execute(select(MascotItem).order_by(MascotItem.price_xp.asc()))
        return list(res.scalars().all())

    async def get_mascot_item(self, item_id: int) -> Optional[MascotItem]:
        res = await self.db.execute(select(MascotItem).where(MascotItem.id == item_id))
        return res.scalar_one_or_none()

    async def get_user_items(self, user_id: int) -> List[UserMascotItem]:
        res = await self.db.execute(
            select(UserMascotItem).where(UserMascotItem.user_id == user_id)
        )
        return list(res.scalars().all())

    async def get_user_item(self, user_id: int, item_id: int) -> Optional[UserMascotItem]:
        res = await self.db.execute(
            select(UserMascotItem).where(
                UserMascotItem.user_id == user_id,
                UserMascotItem.item_id == item_id,
            )
        )
        return res.scalar_one_or_none()

    async def get_or_create_daily_activity(self, user_id: int, activity_date: date) -> DailyActivity:
        res = await self.db.execute(
            select(DailyActivity).where(
                DailyActivity.user_id == user_id,
                DailyActivity.activity_date == activity_date,
            )
        )
        activity = res.scalar_one_or_none()
        if activity is None:
            activity = DailyActivity(
                user_id=user_id,
                activity_date=activity_date,
                xp_earned=0,
                study_minutes=0,
                completed_lessons=0,
            )
            self.db.add(activity)
            await self.db.flush()
        return activity

    async def list_user_achievements(self, user_id: int) -> List[UserAchievement]:
        res = await self.db.execute(
            select(UserAchievement)
            .where(UserAchievement.user_id == user_id)
            .order_by(UserAchievement.unlocked_at.desc())
        )
        return list(res.scalars().all())

    async def list_quiz_history(self, user_id: int, limit: int = 20) -> List[QuizResult]:
        res = await self.db.execute(
            select(QuizResult)
            .where(QuizResult.user_id == user_id)
            .order_by(desc(QuizResult.completed_at))
            .limit(limit)
        )
        return list(res.scalars().all())

    async def get_quiz_result(self, result_id: int) -> Optional[QuizResult]:
        res = await self.db.execute(select(QuizResult).where(QuizResult.id == result_id))
        return res.scalar_one_or_none()

    async def get_speed_match_session(self, session_token: str) -> Optional[SpeedMatchSession]:
        res = await self.db.execute(
            select(SpeedMatchSession).where(SpeedMatchSession.session_token == session_token)
        )
        return res.scalar_one_or_none()

    async def get_personal_best_speed_match(self, user_id: int) -> int:
        res = await self.db.execute(
            select(func.coalesce(func.max(SpeedMatchSession.score), 0)).where(
                SpeedMatchSession.user_id == user_id,
                SpeedMatchSession.submitted_at.is_not(None),
            )
        )
        return int(res.scalar_one() or 0)
