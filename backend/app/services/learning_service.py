from typing import Dict, List, Optional, Set

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import XP_REWARDS
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.learning import Lesson, LessonProgress, Level, Topic
from app.models.user import User
from app.repositories.learning_repo import LearningRepository
from app.repositories.vocab_repo import VocabularyRepository
from app.schemas.learning import (
    LessonBriefOut,
    LessonCompleteRequest,
    LessonCompleteResponse,
    LessonDetailOut,
    LessonQuestionOut,
    LevelOut,
    TopicOut,
    VocabExampleOut,
    VocabularyOut,
)
from app.services.gamification_service import GamificationService
from app.utils.timezone import utc_now_naive


LEVEL_RANK = {"A1": 1, "A2": 2, "B1": 3, "B2": 4}


class LearningService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = LearningRepository(db)
        self.vocab_repo = VocabularyRepository(db)
        self.gamification = GamificationService(db)

    async def get_levels_with_progress(self, user: User) -> List[LevelOut]:
        levels = await self.repo.list_levels()
        topics = await self.repo.list_topics(published_only=True)
        lessons = await self.repo.list_all_published_lessons()
        progress_map = await self.repo.get_user_lesson_progress_map(user.id)

        topic_by_id = {t.id: t for t in topics}
        topics_per_level: Dict[int, List[Topic]] = {}
        for t in topics:
            topics_per_level.setdefault(t.level_id, []).append(t)

        lessons_per_level: Dict[int, List[Lesson]] = {}
        for l in lessons:
            t = topic_by_id.get(l.topic_id)
            if t:
                lessons_per_level.setdefault(t.level_id, []).append(l)

        user_level_rank = LEVEL_RANK.get(user.current_level, 1)
        result: List[LevelOut] = []
        prev_pct = 100.0

        for idx, lvl in enumerate(levels):
            lvl_lessons = lessons_per_level.get(lvl.id, [])
            total_lessons = len(lvl_lessons)
            completed = sum(
                1
                for l in lvl_lessons
                if progress_map.get(l.id) and progress_map[l.id].status == "COMPLETED"
            )
            pct = round((completed / total_lessons) * 100, 1) if total_lessons > 0 else 0.0

            if user.role == "ADMIN" or idx == 0 or lvl.order_index <= user_level_rank:
                is_unlocked = True
            else:
                is_unlocked = prev_pct >= lvl.required_prev_completion_pct

            result.append(
                LevelOut(
                    id=lvl.id,
                    code=lvl.code,
                    name=lvl.name,
                    description=lvl.description,
                    order_index=lvl.order_index,
                    required_prev_completion_pct=lvl.required_prev_completion_pct,
                    is_unlocked=is_unlocked,
                    completion_pct=pct,
                    total_topics=len(topics_per_level.get(lvl.id, [])),
                    completed_lessons=completed,
                    total_lessons=total_lessons,
                )
            )
            prev_pct = pct

        return result

    async def get_unlocked_level_codes(self, user: User) -> Set[str]:
        levels = await self.get_levels_with_progress(user)
        return {lvl.code for lvl in levels if lvl.is_unlocked}

    async def list_topics(self, user: User, level_code: Optional[str] = None) -> List[TopicOut]:
        unlocked_codes = await self.get_unlocked_level_codes(user)
        topics = await self.repo.list_topics(level_code=level_code, published_only=True)
        lessons = await self.repo.list_all_published_lessons()
        progress_map = await self.repo.get_user_lesson_progress_map(user.id)

        lessons_by_topic: Dict[int, List[Lesson]] = {}
        for l in lessons:
            lessons_by_topic.setdefault(l.topic_id, []).append(l)

        output: List[TopicOut] = []
        for t in topics:
            t_lessons = lessons_by_topic.get(t.id, [])
            done = sum(
                1
                for l in t_lessons
                if progress_map.get(l.id) and progress_map[l.id].status == "COMPLETED"
            )
            total = len(t_lessons)
            pct = round((done / total) * 100, 1) if total > 0 else 0.0
            lvl_code = t.level.code if t.level else ""
            output.append(
                TopicOut(
                    id=t.id,
                    level_id=t.level_id,
                    level_code=lvl_code,
                    title=t.title,
                    title_vi=t.title_vi,
                    description=t.description,
                    icon=t.icon,
                    order_index=t.order_index,
                    is_published=t.is_published,
                    is_unlocked=(user.role == "ADMIN" or lvl_code in unlocked_codes),
                    total_lessons=total,
                    completed_lessons=done,
                    completion_pct=pct,
                )
            )
        return output

    async def get_topic_detail(self, user: User, topic_id: int) -> dict:
        topic = await self.repo.get_topic(topic_id)
        if not topic or (not topic.is_published and user.role != "ADMIN"):
            raise NotFoundError("Không tìm thấy chủ đề.")

        unlocked_codes = await self.get_unlocked_level_codes(user)
        lvl_code = topic.level.code if topic.level else "A1"
        topic_unlocked = user.role == "ADMIN" or lvl_code in unlocked_codes

        lessons = await self.repo.list_lessons_by_topic(topic_id, published_only=(user.role != "ADMIN"))
        progress_map = await self.repo.get_user_lesson_progress_map(user.id)

        lesson_items: List[LessonBriefOut] = []
        prev_completed = True
        for idx, lesson in enumerate(lessons):
            lp = progress_map.get(lesson.id)
            status = lp.status if lp else "NOT_STARTED"
            pct = lp.completion_percentage if lp else 0
            is_unlocked = topic_unlocked and (user.role == "ADMIN" or idx == 0 or prev_completed)
            lesson_items.append(
                LessonBriefOut(
                    id=lesson.id,
                    topic_id=lesson.topic_id,
                    title=lesson.title,
                    description=lesson.description,
                    order_index=lesson.order_index,
                    estimated_minutes=lesson.estimated_minutes,
                    xp_reward=lesson.xp_reward,
                    is_published=lesson.is_published,
                    status=status,
                    completion_percentage=pct,
                    is_unlocked=is_unlocked,
                )
            )
            prev_completed = status == "COMPLETED"

        return {
            "topic": TopicOut(
                id=topic.id,
                level_id=topic.level_id,
                level_code=lvl_code,
                title=topic.title,
                title_vi=topic.title_vi,
                description=topic.description,
                icon=topic.icon,
                order_index=topic.order_index,
                is_published=topic.is_published,
                is_unlocked=topic_unlocked,
                total_lessons=len(lesson_items),
                completed_lessons=sum(1 for l in lesson_items if l.status == "COMPLETED"),
                completion_pct=round(
                    (sum(1 for l in lesson_items if l.status == "COMPLETED") / len(lesson_items)) * 100, 1
                )
                if lesson_items
                else 0.0,
            ),
            "lessons": lesson_items,
        }

    async def _ensure_lesson_unlocked(self, user: User, lesson: Lesson) -> None:
        if user.role == "ADMIN":
            return
        topic = lesson.topic
        lvl_code = topic.level.code if topic and topic.level else "A1"
        unlocked_codes = await self.get_unlocked_level_codes(user)
        if lvl_code not in unlocked_codes:
            raise ForbiddenError(f"Cấp độ {lvl_code} chưa được mở khóa. Hãy hoàn thành cấp độ trước đó.")

        sibling_lessons = await self.repo.list_lessons_by_topic(lesson.topic_id, published_only=True)
        progress_map = await self.repo.get_user_lesson_progress_map(user.id)
        for idx, sib in enumerate(sibling_lessons):
            if sib.id == lesson.id:
                if idx == 0:
                    return
                prev_sib = sibling_lessons[idx - 1]
                prev_lp = progress_map.get(prev_sib.id)
                if not prev_lp or prev_lp.status != "COMPLETED":
                    raise ForbiddenError("Hãy hoàn thành bài học trước đó trong chủ đề để mở khóa bài này.")
                return

    async def get_lesson_detail(self, user: User, lesson_id: int) -> LessonDetailOut:
        lesson = await self.repo.get_lesson(lesson_id)
        if not lesson or (not lesson.is_published and user.role != "ADMIN"):
            raise NotFoundError("Không tìm thấy bài học.")
        await self._ensure_lesson_unlocked(user, lesson)

        lp = await self.repo.get_lesson_progress(user.id, lesson.id)
        questions = await self.repo.list_lesson_questions(lesson.id)
        vocabs = await self.vocab_repo.list_vocabularies(lesson_id=lesson.id, limit=50)
        if not vocabs:
            vocabs = await self.vocab_repo.list_vocabularies(topic_id=lesson.topic_id, limit=20)
        vocab_progress_map = await self.vocab_repo.get_user_progress_map(user.id)

        vocab_out: List[VocabularyOut] = []
        for v in vocabs:
            vp = vocab_progress_map.get(v.id)
            vocab_out.append(
                VocabularyOut(
                    id=v.id,
                    topic_id=v.topic_id,
                    lesson_id=v.lesson_id,
                    word=v.word,
                    ipa=v.ipa,
                    part_of_speech=v.part_of_speech,
                    meaning_vi=v.meaning_vi,
                    image_url=v.image_url,
                    audio_url=v.audio_url or f"/api/vocabulary/{v.id}/audio",
                    collocations_json=v.collocations_json,
                    examples=[VocabExampleOut.model_validate(e) for e in v.examples],
                    mastery_level=vp.mastery_level if vp else 0,
                    is_known=vp.is_known if vp else False,
                    wrong_count=vp.wrong_count if vp else 0,
                    next_review_date=vp.next_review_date if vp else None,
                )
            )

        grouped: Dict[str, List[LessonQuestionOut]] = {
            "VOCABULARY": [],
            "LISTENING": [],
            "SPEAKING": [],
            "WRITING": [],
        }
        for q in questions:
            grouped.setdefault(q.skill_type, []).append(LessonQuestionOut.model_validate(q))

        topic = lesson.topic
        lvl_code = topic.level.code if topic and topic.level else "A1"
        return LessonDetailOut(
            lesson=LessonBriefOut(
                id=lesson.id,
                topic_id=lesson.topic_id,
                title=lesson.title,
                description=lesson.description,
                order_index=lesson.order_index,
                estimated_minutes=lesson.estimated_minutes,
                xp_reward=lesson.xp_reward,
                is_published=lesson.is_published,
                status=lp.status if lp else "NOT_STARTED",
                completion_percentage=lp.completion_percentage if lp else 0,
                is_unlocked=True,
            ),
            topic_title=topic.title if topic else "",
            topic_title_vi=topic.title_vi if topic else "",
            level_code=lvl_code,
            vocabularies=vocab_out,
            questions_by_skill=grouped,
        )

    async def start_lesson(self, user: User, lesson_id: int) -> LessonBriefOut:
        lesson = await self.repo.get_lesson(lesson_id)
        if not lesson or not lesson.is_published:
            raise NotFoundError("Không tìm thấy bài học.")
        await self._ensure_lesson_unlocked(user, lesson)

        lp = await self.repo.get_lesson_progress(user.id, lesson.id)
        if lp is None:
            lp = LessonProgress(
                user_id=user.id,
                lesson_id=lesson.id,
                status="IN_PROGRESS",
                completion_percentage=10,
                xp_claimed=False,
            )
            self.db.add(lp)
            await self.db.commit()
        return LessonBriefOut(
            id=lesson.id,
            topic_id=lesson.topic_id,
            title=lesson.title,
            description=lesson.description,
            order_index=lesson.order_index,
            estimated_minutes=lesson.estimated_minutes,
            xp_reward=lesson.xp_reward,
            is_published=lesson.is_published,
            status=lp.status,
            completion_percentage=lp.completion_percentage,
            is_unlocked=True,
        )

    async def complete_lesson(
        self,
        user: User,
        lesson_id: int,
        payload: LessonCompleteRequest,
    ) -> LessonCompleteResponse:
        lesson = await self.repo.get_lesson(lesson_id)
        if not lesson or not lesson.is_published:
            raise NotFoundError("Không tìm thấy bài học.")
        await self._ensure_lesson_unlocked(user, lesson)

        lp = await self.repo.get_lesson_progress(user.id, lesson.id)
        if lp is None:
            lp = LessonProgress(
                user_id=user.id,
                lesson_id=lesson.id,
                status="COMPLETED",
                completion_percentage=100,
                xp_claimed=False,
                completed_at=utc_now_naive(),
            )
            self.db.add(lp)
            await self.db.flush()

        lp.status = "COMPLETED"
        lp.completion_percentage = max(lp.completion_percentage, payload.completion_percentage)
        if lp.completed_at is None:
            lp.completed_at = utc_now_naive()

        xp_awarded = 0
        if not lp.xp_claimed:
            lp.xp_claimed = True
            reward = lesson.xp_reward or XP_REWARDS["LESSON_COMPLETE_DEFAULT"]
            xp_awarded = await self.gamification.award_xp(
                user,
                amount=reward,
                study_minutes=payload.study_minutes,
                completed_lesson=True,
            )
            msg = f"Chúc mừng! Bạn đã hoàn thành bài học và nhận {xp_awarded} XP."
        else:
            # Already claimed once — prevent infinite XP farming on refresh/resubmit
            self.gamification.update_streak_on_study(user)
            msg = "Bạn đã ôn lại bài học thành công (XP đã được nhận ở lần hoàn thành đầu tiên)."

        unlocked_achievements = await self.gamification.check_and_unlock_achievements(user)

        # Check if next level just unlocked
        levels_after = await self.get_levels_with_progress(user)
        next_level_unlocked = None
        for lvl in levels_after:
            if lvl.is_unlocked and LEVEL_RANK.get(lvl.code, 1) > LEVEL_RANK.get(user.current_level, 1):
                user.current_level = lvl.code
                next_level_unlocked = lvl.code

        await self.db.commit()
        return LessonCompleteResponse(
            lesson_id=lesson.id,
            status=lp.status,
            xp_awarded=xp_awarded,
            total_xp=user.total_xp,
            current_streak=user.current_streak,
            newly_unlocked_achievements=unlocked_achievements,
            next_level_unlocked=next_level_unlocked,
            message=msg,
        )
