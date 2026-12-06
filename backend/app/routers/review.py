from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import XP_REWARDS
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.gamification import QuizResult
from app.models.user import User
from app.repositories.vocab_repo import VocabularyRepository
from app.schemas.learning import (
    DailyReviewSubmitRequest,
    DailyReviewSubmitResponse,
    VocabAnswerRequest,
    VocabExampleOut,
    VocabularyOut,
)
from app.services.gamification_service import GamificationService
from app.services.srs_service import SRSService
from app.utils.timezone import today_vn

router = APIRouter(prefix="/api/review", tags=["Daily Review"])


@router.get("/daily")
async def get_daily_review(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    today = today_vn()
    repo = VocabularyRepository(db)
    due = await repo.get_due_reviews(current_user.id, today, limit=10)

    items = []
    for vp in due:
        if not vp.vocabulary:
            continue
        v = vp.vocabulary
        items.append(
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
                mastery_level=vp.mastery_level,
                is_known=vp.is_known,
                wrong_count=vp.wrong_count,
                next_review_date=vp.next_review_date,
            )
        )

    return {
        "date": today.isoformat(),
        "last_study_date": current_user.last_study_date.isoformat() if current_user.last_study_date else None,
        "due_count": len(items),
        "items": items,
        "message": (
            f"Bạn có {len(items)} từ vựng cần ôn tập hôm nay."
            if items
            else "Tuyệt vời! Bạn không còn từ vựng nào đến hạn ôn tập hôm nay."
        ),
    }


@router.post("/daily/submit", response_model=DailyReviewSubmitResponse)
async def submit_daily_review(
    payload: DailyReviewSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    today = today_vn()
    srs = SRSService(db)
    gamif = GamificationService(db)

    results = []
    correct_count = 0
    for item in payload.items:
        mode = "listen_fill" if item.user_input is not None else "mark"
        res = await srs.process_vocab_answer(
            current_user,
            item.vocabulary_id,
            VocabAnswerRequest(user_input=item.user_input, is_known=item.is_known, mode=mode),
        )
        if res.is_correct:
            correct_count += 1
        results.append(res)

    # Check if daily review completion XP already awarded today
    existing_daily = (
        await db.execute(
            select(QuizResult).where(
                QuizResult.user_id == current_user.id,
                QuizResult.quiz_type == "DAILY_REVIEW",
            )
        )
    ).scalars().all()
    already_claimed_today = any(r.completed_at.date() == today for r in existing_daily)

    xp_bonus = 0
    if not already_claimed_today and len(results) > 0:
        xp_bonus = await gamif.award_xp(current_user, XP_REWARDS["DAILY_REVIEW_COMPLETE"], study_minutes=3)

    db.add(
        QuizResult(
            user_id=current_user.id,
            lesson_id=None,
            quiz_type="DAILY_REVIEW",
            score=round((correct_count / len(results)) * 100.0, 1) if results else 0.0,
            total_questions=len(results),
            correct_answers=correct_count,
            xp_awarded=xp_bonus,
        )
    )
    await gamif.check_and_unlock_achievements(current_user)
    await db.commit()

    return DailyReviewSubmitResponse(
        total_reviewed=len(results),
        correct_count=correct_count,
        xp_awarded=xp_bonus + sum(r.xp_awarded for r in results),
        results=results,
    )
