from datetime import date, timedelta
from typing import List

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import ACHIEVEMENT_DEFINITIONS, XP_REWARDS
from app.models.gamification import (
    DailyActivity,
    QuizResult,
    SpeakingAttempt,
    UserAchievement,
    WritingAttempt,
)
from app.models.learning import LessonProgress
from app.models.user import LearningGoal, User
from app.models.vocabulary import UserVocabProgress
from app.repositories.gamification_repo import GamificationRepository
from app.utils.timezone import today_vn


class GamificationService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = GamificationRepository(db)

    def update_streak_on_study(self, user: User, study_date: date | None = None) -> bool:
        """Update streak based on Asia/Ho_Chi_Minh calendar date. Returns True if streak changed."""
        today = study_date or today_vn()
        if user.last_study_date == today:
            return False

        if user.last_study_date == today - timedelta(days=1):
            user.current_streak += 1
        else:
            user.current_streak = 1

        if user.current_streak > user.longest_streak:
            user.longest_streak = user.current_streak

        user.last_study_date = today
        return True

    async def award_xp(
        self,
        user: User,
        amount: int,
        study_minutes: int = 0,
        completed_lesson: bool = False,
        record_study_activity: bool = True,
    ) -> int:
        """Atomically award XP, log daily activity, update streak, and check daily goal bonus."""
        today = today_vn()
        total_added = max(0, amount)
        if total_added > 0:
            user.total_xp += total_added

        if record_study_activity:
            self.update_streak_on_study(user, today)
            daily = await self.repo.get_or_create_daily_activity(user.id, today)
            daily.xp_earned += total_added
            daily.study_minutes += max(0, study_minutes)
            if completed_lesson:
                daily.completed_lessons += 1

            # Check daily goal completion bonus (awarded once per day)
            goal_res = await self.db.execute(select(LearningGoal).where(LearningGoal.user_id == user.id))
            goal = goal_res.scalar_one_or_none()
            target_xp = goal.daily_xp_target if goal else 30
            if not daily.daily_goal_xp_claimed and daily.xp_earned >= target_xp:
                bonus = XP_REWARDS["DAILY_GOAL_COMPLETE"]
                daily.daily_goal_xp_claimed = True
                daily.xp_earned += bonus
                user.total_xp += bonus
                total_added += bonus

        await self.db.flush()
        return total_added

    async def check_and_unlock_achievements(self, user: User) -> List[str]:
        """Evaluate all achievement rules and unlock any newly earned badges."""
        existing_res = await self.db.execute(
            select(UserAchievement.achievement_code).where(UserAchievement.user_id == user.id)
        )
        existing_codes = set(existing_res.scalars().all())
        newly_unlocked: List[str] = []

        async def _unlock(code: str) -> None:
            if code in existing_codes or code not in ACHIEVEMENT_DEFINITIONS:
                return
            meta = ACHIEVEMENT_DEFINITIONS[code]
            self.db.add(
                UserAchievement(
                    user_id=user.id,
                    achievement_code=code,
                    title=meta["title"],
                    description=meta["description"],
                )
            )
            existing_codes.add(code)
            newly_unlocked.append(meta["title"])

        # 1. First Lesson
        lessons_done = int(
            (
                await self.db.execute(
                    select(func.count(LessonProgress.id)).where(
                        LessonProgress.user_id == user.id,
                        LessonProgress.status == "COMPLETED",
                    )
                )
            ).scalar_one()
            or 0
        )
        if lessons_done >= 1:
            await _unlock("FIRST_LESSON")

        # 2. First 100 XP
        if user.total_xp >= 100:
            await _unlock("FIRST_100_XP")

        # 3. Streaks
        if user.current_streak >= 3:
            await _unlock("STREAK_3")
        if user.current_streak >= 7:
            await _unlock("STREAK_7")
        if user.current_streak >= 30:
            await _unlock("STREAK_30")

        # 4. Vocabulary Master
        known_vocab = int(
            (
                await self.db.execute(
                    select(func.count(UserVocabProgress.id)).where(
                        UserVocabProgress.user_id == user.id,
                        UserVocabProgress.is_known.is_(True),
                    )
                )
            ).scalar_one()
            or 0
        )
        if known_vocab >= 15:
            await _unlock("VOCAB_MASTER")

        # 5. Listening Beginner
        good_quiz = (
            await self.db.execute(
                select(QuizResult.id).where(
                    QuizResult.user_id == user.id,
                    QuizResult.score >= 60.0,
                ).limit(1)
            )
        ).scalar_one_or_none()
        if good_quiz:
            await _unlock("LISTENING_BEGINNER")

        # 6. Speaking Star
        good_speak = (
            await self.db.execute(
                select(SpeakingAttempt.id).where(
                    SpeakingAttempt.user_id == user.id,
                    SpeakingAttempt.score >= 75.0,
                ).limit(1)
            )
        ).scalar_one_or_none()
        if good_speak:
            await _unlock("SPEAKING_STAR")

        # 7. Writing Expert
        good_write = (
            await self.db.execute(
                select(WritingAttempt.id).where(
                    WritingAttempt.user_id == user.id,
                    WritingAttempt.score >= 80.0,
                ).limit(1)
            )
        ).scalar_one_or_none()
        if good_write:
            await _unlock("WRITING_EXPERT")

        await self.db.flush()
        return newly_unlocked

    @staticmethod
    def compute_mascot_state(user: User, today: date | None = None) -> str:
        ref_today = today or today_vn()
        if user.current_streak >= 7 or user.total_xp >= 200:
            return "crown"
        if user.last_study_date and user.last_study_date < ref_today and user.current_streak > 0:
            return "streak_warning"
        return "normal"
