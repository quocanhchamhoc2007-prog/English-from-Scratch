from datetime import timedelta
from typing import Any, Dict, List

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import ACHIEVEMENT_DEFINITIONS
from app.models.gamification import DailyActivity, UserAchievement
from app.models.learning import Lesson, LessonProgress
from app.models.user import LearningGoal, User
from app.models.vocabulary import UserVocabProgress
from app.repositories.gamification_repo import GamificationRepository
from app.repositories.learning_repo import LearningRepository
from app.repositories.vocab_repo import VocabularyRepository
from app.services.gamification_service import GamificationService
from app.services.learning_service import LearningService
from app.utils.timezone import today_vn


class DashboardService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.learning_repo = LearningRepository(db)
        self.vocab_repo = VocabularyRepository(db)
        self.gamif_repo = GamificationRepository(db)
        self.learning_svc = LearningService(db)

    async def get_dashboard(self, user: User) -> Dict[str, Any]:
        today = today_vn()
        levels = await self.learning_svc.get_levels_with_progress(user)
        all_lessons = await self.learning_repo.list_all_published_lessons()
        lp_map = await self.learning_repo.get_user_lesson_progress_map(user.id)

        completed_lessons_count = sum(1 for lp in lp_map.values() if lp.status == "COMPLETED")
        total_lessons_count = len(all_lessons)
        overall_pct = round((completed_lessons_count / total_lessons_count) * 100, 1) if total_lessons_count else 0.0

        learned_vocab_count = int(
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

        total_minutes = int(
            (
                await self.db.execute(
                    select(func.coalesce(func.sum(DailyActivity.study_minutes), 0)).where(
                        DailyActivity.user_id == user.id
                    )
                )
            ).scalar_one()
            or 0
        )

        # Continue learning: first IN_PROGRESS lesson, or first unlocked NOT_STARTED lesson
        continue_lesson = None
        unlocked_codes = {l.code for l in levels if l.is_unlocked}
        for lesson in all_lessons:
            lp = lp_map.get(lesson.id)
            if lp and lp.status == "IN_PROGRESS":
                continue_lesson = self._serialize_lesson_card(lesson, lp.status, lp.completion_percentage)
                break
        if continue_lesson is None:
            for lesson in all_lessons:
                lvl_code = lesson.topic.level.code if lesson.topic and lesson.topic.level else "A1"
                if lvl_code not in unlocked_codes:
                    continue
                lp = lp_map.get(lesson.id)
                if not lp or lp.status != "COMPLETED":
                    continue_lesson = self._serialize_lesson_card(lesson, "NOT_STARTED", 0)
                    break

        # Recommended lessons (up to 3 unlocked incomplete lessons in user's current level or next)
        recommended = []
        for lesson in all_lessons:
            lvl_code = lesson.topic.level.code if lesson.topic and lesson.topic.level else "A1"
            if lvl_code not in unlocked_codes:
                continue
            lp = lp_map.get(lesson.id)
            if not lp or lp.status != "COMPLETED":
                recommended.append(
                    self._serialize_lesson_card(
                        lesson,
                        lp.status if lp else "NOT_STARTED",
                        lp.completion_percentage if lp else 0,
                    )
                )
            if len(recommended) >= 3:
                break

        due_vocabs = await self.vocab_repo.get_due_reviews(user.id, today, limit=10)
        today_activity = await self.gamif_repo.get_or_create_daily_activity(user.id, today)
        goal_res = await self.db.execute(select(LearningGoal).where(LearningGoal.user_id == user.id))
        goal = goal_res.scalar_one_or_none()
        daily_xp_target = goal.daily_xp_target if goal else 30

        # Equipped mascot items
        user_items = await self.gamif_repo.get_user_items(user.id)
        equipped_items = [
            {
                "id": ui.item.id,
                "name": ui.item.name,
                "item_type": ui.item.item_type,
                "css_class": ui.item.css_class,
                "image_url": ui.item.image_url,
            }
            for ui in user_items
            if ui.is_equipped and ui.item
        ]

        achievements = await self.get_achievements_status(user.id)
        activities = await self.get_recent_activities(user.id, days=14)
        mascot_state = GamificationService.compute_mascot_state(user, today)

        return {
            "user": {
                "id": user.id,
                "username": user.username,
                "avatar_url": user.avatar_url,
                "current_level": user.current_level,
                "total_xp": user.total_xp,
                "current_streak": user.current_streak,
                "longest_streak": user.longest_streak,
                "last_study_date": user.last_study_date,
                "onboarding_completed": user.onboarding_completed,
                "mascot": {
                    "id": user.mascot.id,
                    "code": user.mascot.code,
                    "name": user.mascot.name,
                    "description": user.mascot.description,
                    "avatar_url": user.mascot.avatar_url,
                    "state": mascot_state,
                    "equipped_items": equipped_items,
                }
                if user.mascot
                else None,
            },
            "stats": {
                "total_xp": user.total_xp,
                "current_streak": user.current_streak,
                "completed_lessons": completed_lessons_count,
                "total_lessons": total_lessons_count,
                "learned_vocabularies": learned_vocab_count,
                "course_completion_pct": overall_pct,
                "total_study_minutes": total_minutes,
                "today_xp": today_activity.xp_earned,
                "daily_xp_target": daily_xp_target,
            },
            "continue_lesson": continue_lesson,
            "levels": [lvl.model_dump() for lvl in levels],
            "recommended_lessons": recommended,
            "due_vocab_count": len(due_vocabs),
            "due_vocabs_preview": [
                {
                    "id": vp.vocabulary.id,
                    "word": vp.vocabulary.word,
                    "meaning_vi": vp.vocabulary.meaning_vi,
                    "wrong_count": vp.wrong_count,
                }
                for vp in due_vocabs[:5]
                if vp.vocabulary
            ],
            "achievements": achievements,
            "recent_activities": activities,
            "streak_warning": mascot_state == "streak_warning",
        }

    @staticmethod
    def _serialize_lesson_card(lesson: Lesson, status: str, pct: int) -> Dict[str, Any]:
        topic = lesson.topic
        lvl_code = topic.level.code if topic and topic.level else "A1"
        return {
            "id": lesson.id,
            "title": lesson.title,
            "description": lesson.description,
            "topic_id": lesson.topic_id,
            "topic_title": topic.title if topic else "",
            "topic_title_vi": topic.title_vi if topic else "",
            "level_code": lvl_code,
            "estimated_minutes": lesson.estimated_minutes,
            "xp_reward": lesson.xp_reward,
            "status": status,
            "completion_percentage": pct,
        }

    async def get_recent_activities(self, user_id: int, days: int = 14) -> List[Dict[str, Any]]:
        today = today_vn()
        start_date = today - timedelta(days=days - 1)
        res = await self.db.execute(
            select(DailyActivity)
            .where(
                DailyActivity.user_id == user_id,
                DailyActivity.activity_date >= start_date,
            )
            .order_by(DailyActivity.activity_date.asc())
        )
        by_date = {a.activity_date: a for a in res.scalars().all()}
        history = []
        for i in range(days):
            d = start_date + timedelta(days=i)
            act = by_date.get(d)
            history.append(
                {
                    "activity_date": d.isoformat(),
                    "xp_earned": act.xp_earned if act else 0,
                    "study_minutes": act.study_minutes if act else 0,
                    "completed_lessons": act.completed_lessons if act else 0,
                }
            )
        return history

    async def get_achievements_status(self, user_id: int) -> List[Dict[str, Any]]:
        unlocked = await self.gamif_repo.list_user_achievements(user_id)
        unlocked_map = {a.achievement_code: a for a in unlocked}
        items = []
        for code, meta in ACHIEVEMENT_DEFINITIONS.items():
            ua = unlocked_map.get(code)
            items.append(
                {
                    "code": code,
                    "title": meta["title"],
                    "description": meta["description"],
                    "unlocked": ua is not None,
                    "unlocked_at": ua.unlocked_at.isoformat() if ua else None,
                }
            )
        return items
