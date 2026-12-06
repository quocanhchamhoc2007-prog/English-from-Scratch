from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.core.exceptions import ForbiddenError, NotFoundError, ValidationAppError
from app.database.connection import get_db
from app.models.gamification import QuizResult
from app.models.user import User
from app.repositories.gamification_repo import GamificationRepository
from app.repositories.learning_repo import LearningRepository
from app.schemas.learning import QuizQuestionReview, QuizSubmitRequest, QuizSubmitResponse
from app.services.gamification_service import GamificationService
from app.utils.sanitizer import normalize_answer

router = APIRouter(prefix="/api/quiz", tags=["Quiz & Listening"])


@router.post("/submit", response_model=QuizSubmitResponse)
async def submit_quiz(
    payload: QuizSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    learning_repo = LearningRepository(db)
    lesson = await learning_repo.get_lesson(payload.lesson_id)
    if not lesson:
        raise NotFoundError("Không tìm thấy bài học.")

    questions = await learning_repo.list_lesson_questions(lesson.id)
    q_map = {q.id: q for q in questions}
    if not q_map:
        raise ValidationAppError("Bài học này chưa có câu hỏi để chấm điểm.")

    reviews: list[QuizQuestionReview] = []
    correct_count = 0
    for item in payload.answers:
        q = q_map.get(item.question_id)
        if not q:
            continue
        expected = q.correct_answer or ""
        is_correct = normalize_answer(item.answer) == normalize_answer(expected)
        if is_correct:
            correct_count += 1
        reviews.append(
            QuizQuestionReview(
                question_id=q.id,
                question_content=q.question_content,
                user_answer=item.answer,
                correct_answer=expected,
                is_correct=is_correct,
                explanation=q.explanation,
            )
        )

    total = len(reviews)
    if total == 0:
        raise ValidationAppError("Không có câu trả lời hợp lệ thuộc bài học này.")

    score = round((correct_count / total) * 100.0, 1)
    # Award small practice XP per quiz submission (capped and proportional to correct answers)
    xp_awarded = correct_count * 2
    gamif = GamificationService(db)
    if xp_awarded > 0:
        xp_awarded = await gamif.award_xp(current_user, xp_awarded, study_minutes=3)
    else:
        gamif.update_streak_on_study(current_user)

    qr = QuizResult(
        user_id=current_user.id,
        lesson_id=lesson.id,
        quiz_type=payload.quiz_type,
        score=score,
        total_questions=total,
        correct_answers=correct_count,
        xp_awarded=xp_awarded,
        details_json={"reviews": [r.model_dump() for r in reviews]},
    )
    db.add(qr)
    await db.flush()
    unlocked = await gamif.check_and_unlock_achievements(current_user)
    await db.commit()
    await db.refresh(qr)

    return QuizSubmitResponse(
        result_id=qr.id,
        score=score,
        total_questions=total,
        correct_answers=correct_count,
        xp_awarded=xp_awarded,
        reviews=reviews,
        newly_unlocked_achievements=unlocked,
    )


@router.get("/history")
async def get_quiz_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    results = await GamificationRepository(db).list_quiz_history(current_user.id)
    return [
        {
            "id": r.id,
            "lesson_id": r.lesson_id,
            "quiz_type": r.quiz_type,
            "score": r.score,
            "total_questions": r.total_questions,
            "correct_answers": r.correct_answers,
            "xp_awarded": r.xp_awarded,
            "completed_at": r.completed_at,
        }
        for r in results
    ]


@router.get("/results/{result_id}")
async def get_quiz_result_detail(
    result_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    qr = await GamificationRepository(db).get_quiz_result(result_id)
    if not qr:
        raise NotFoundError("Không tìm thấy kết quả bài kiểm tra.")
    if qr.user_id != current_user.id and current_user.role != "ADMIN":
        raise ForbiddenError("Bạn không có quyền xem kết quả của người dùng khác.")
    return {
        "id": qr.id,
        "lesson_id": qr.lesson_id,
        "quiz_type": qr.quiz_type,
        "score": qr.score,
        "total_questions": qr.total_questions,
        "correct_answers": qr.correct_answers,
        "xp_awarded": qr.xp_awarded,
        "details_json": qr.details_json,
        "completed_at": qr.completed_at,
    }
