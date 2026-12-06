from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.core.exceptions import NotFoundError
from app.database.connection import get_db
from app.models.learning import LessonQuestion
from app.models.user import User
from app.repositories.learning_repo import LearningRepository
from app.schemas.learning import (
    LessonBriefOut,
    LessonCompleteRequest,
    LessonCompleteResponse,
    LessonDetailOut,
    LevelOut,
    TopicOut,
)
from app.services.learning_service import LearningService
from app.utils.audio import get_or_create_tts_wav

router = APIRouter(prefix="/api", tags=["Learning Path & Lessons"])


@router.get("/levels", response_model=List[LevelOut])
async def list_levels(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await LearningService(db).get_levels_with_progress(current_user)


@router.get("/topics", response_model=List[TopicOut])
async def list_topics(
    level_code: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await LearningService(db).list_topics(current_user, level_code=level_code)


@router.get("/topics/{topic_id}")
async def get_topic(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await LearningService(db).get_topic_detail(current_user, topic_id)


@router.get("/lessons/{lesson_id}", response_model=LessonDetailOut)
async def get_lesson(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await LearningService(db).get_lesson_detail(current_user, lesson_id)


@router.post("/lessons/{lesson_id}/start", response_model=LessonBriefOut)
async def start_lesson(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await LearningService(db).start_lesson(current_user, lesson_id)


@router.post("/lessons/{lesson_id}/complete", response_model=LessonCompleteResponse)
async def complete_lesson(
    lesson_id: int,
    payload: LessonCompleteRequest = LessonCompleteRequest(),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await LearningService(db).complete_lesson(current_user, lesson_id, payload)


@router.get("/lessons/{lesson_id}/progress")
async def get_lesson_progress(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = LearningRepository(db)
    lesson = await repo.get_lesson(lesson_id)
    if not lesson:
        raise NotFoundError("Không tìm thấy bài học.")
    lp = await repo.get_lesson_progress(current_user.id, lesson_id)
    return {
        "lesson_id": lesson_id,
        "status": lp.status if lp else "NOT_STARTED",
        "completion_percentage": lp.completion_percentage if lp else 0,
        "xp_claimed": lp.xp_claimed if lp else False,
        "completed_at": lp.completed_at if lp else None,
    }


@router.get("/questions/{question_id}/audio")
async def get_question_audio(
    question_id: int,
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(LessonQuestion).where(LessonQuestion.id == question_id))
    q = res.scalar_one_or_none()
    if not q:
        raise NotFoundError("Không tìm thấy câu hỏi.")

    # Extract quoted English dialogue/sentence if present, else speak question content
    text = q.question_content
    if '"' in text:
        parts = text.split('"')
        if len(parts) >= 2 and len(parts[1].strip()) > 2:
            text = parts[1].strip()
    wav_path = await get_or_create_tts_wav(text, prefix=f"q{question_id}")
    return FileResponse(path=str(wav_path), media_type="audio/wav", filename=f"question_{question_id}.wav")
