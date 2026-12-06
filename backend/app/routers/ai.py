from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import XP_REWARDS
from app.core.dependencies import get_current_user
from app.core.rate_limit import limit_requests
from app.database.connection import get_db
from app.models.ai_log import AIUsageLog
from app.models.gamification import SpeakingAttempt, WritingAttempt
from app.models.user import User
from app.schemas.ai import (
    AIConversationRequest,
    AIConversationResponse,
    DictionaryRequest,
    DictionaryResponse,
    SpeakingEvaluateRequest,
    SpeakingEvaluateResponse,
    WritingErrorItem,
    WritingEvaluateRequest,
    WritingEvaluateResponse,
)
from app.services.gamification_service import GamificationService
from app.services.gemini_service import GeminiService

router = APIRouter(prefix="/api/ai", tags=["AI Engine (Gemini)"])


@router.post(
    "/dictionary",
    response_model=DictionaryResponse,
    dependencies=[Depends(limit_requests("ai_dict", max_requests=20, window_seconds=60))],
)
async def ai_dictionary(
    payload: DictionaryRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await GeminiService(db).dictionary_lookup(current_user, payload)


@router.post(
    "/speaking/evaluate",
    response_model=SpeakingEvaluateResponse,
    dependencies=[Depends(limit_requests("ai_speak", max_requests=15, window_seconds=60))],
)
async def ai_speaking_evaluate(
    payload: SpeakingEvaluateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    llm_res = await GeminiService(db).evaluate_speaking(current_user, payload)
    gamif = GamificationService(db)
    xp_awarded = await gamif.award_xp(
        current_user,
        XP_REWARDS["SPEAKING_PRACTICE"] if llm_res.score >= 50 else 2,
        study_minutes=2,
    )
    attempt = SpeakingAttempt(
        user_id=current_user.id,
        lesson_id=payload.lesson_id,
        question_id=payload.question_id,
        expected_text=payload.expected_text,
        recognized_text=payload.recognized_text,
        evaluation_json=llm_res.model_dump(),
        score=llm_res.score,
    )
    db.add(attempt)
    await db.flush()
    await gamif.check_and_unlock_achievements(current_user)
    await db.commit()
    await db.refresh(attempt)

    return SpeakingEvaluateResponse(
        attempt_id=attempt.id,
        expected_text=payload.expected_text,
        recognized_text=payload.recognized_text,
        match_percentage=llm_res.match_percentage,
        missing_words=llm_res.missing_words,
        extra_words=llm_res.extra_words,
        grammar_notes=llm_res.grammar_notes,
        natural_suggestions=llm_res.natural_suggestions,
        clarity_note=llm_res.clarity_note,
        feedback_vi=llm_res.feedback_vi,
        score=llm_res.score,
        xp_awarded=xp_awarded,
    )


@router.post(
    "/writing/evaluate",
    response_model=WritingEvaluateResponse,
    dependencies=[Depends(limit_requests("ai_write", max_requests=15, window_seconds=60))],
)
async def ai_writing_evaluate(
    payload: WritingEvaluateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    llm_res = await GeminiService(db).evaluate_writing(current_user, payload)
    gamif = GamificationService(db)
    xp_awarded = await gamif.award_xp(
        current_user,
        XP_REWARDS["WRITING_PRACTICE"] if llm_res.score >= 50 else 2,
        study_minutes=3,
    )
    attempt = WritingAttempt(
        user_id=current_user.id,
        lesson_id=payload.lesson_id,
        question_id=payload.question_id,
        original_text=payload.user_text,
        corrected_text=llm_res.corrected_text,
        evaluation_json=llm_res.model_dump(),
        score=llm_res.score,
    )
    db.add(attempt)
    await db.flush()
    await gamif.check_and_unlock_achievements(current_user)
    await db.commit()
    await db.refresh(attempt)

    errors = [
        WritingErrorItem(
            category=e.get("category", "Grammar"),
            original=e.get("original", ""),
            correction=e.get("correction", ""),
            explanation_vi=e.get("explanation_vi", ""),
        )
        for e in llm_res.errors
    ]

    return WritingEvaluateResponse(
        attempt_id=attempt.id,
        score=llm_res.score,
        original_text=payload.user_text,
        corrected_text=llm_res.corrected_text,
        errors=errors,
        explanation_vi=llm_res.explanation_vi,
        suggestions=llm_res.suggestions,
        xp_awarded=xp_awarded,
    )


@router.post(
    "/conversation",
    response_model=AIConversationResponse,
    dependencies=[Depends(limit_requests("ai_conv", max_requests=20, window_seconds=60))],
)
async def ai_conversation(
    payload: AIConversationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await GeminiService(db).conversation_turn(current_user, payload)


@router.get("/usage")
async def get_my_ai_usage(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(AIUsageLog)
        .where(AIUsageLog.user_id == current_user.id)
        .order_by(desc(AIUsageLog.created_at))
        .limit(30)
    )
    logs = res.scalars().all()
    return [
        {
            "id": log.id,
            "feature_type": log.feature_type,
            "model_name": log.model_name,
            "status": log.status,
            "latency_ms": log.latency_ms,
            "created_at": log.created_at,
        }
        for log in logs
    ]
