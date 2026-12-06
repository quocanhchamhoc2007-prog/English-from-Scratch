from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.core.exceptions import ConflictError, NotFoundError
from app.database.connection import get_db
from app.models.gamification import DailyActivity, SpeakingAttempt, WritingAttempt
from app.models.learning import LessonProgress
from app.models.user import LearningGoal, User
from app.models.vocabulary import UserVocabProgress
from app.repositories.gamification_repo import GamificationRepository
from app.repositories.user_repo import UserRepository
from app.schemas.auth import LearningGoalOut, PlacementSubmitRequest, UpdateProfileRequest, UserOut

router = APIRouter(prefix="/api/users", tags=["Users"])

PLACEMENT_QUESTIONS = [
    {
        "id": 1,
        "question": "Hello! How ___ you today?",
        "options": ["is", "are", "am", "be"],
        "answer": "are",
        "weight": 1,
    },
    {
        "id": 2,
        "question": "Excuse me, ___ much is this notebook?",
        "options": ["how", "what", "when", "who"],
        "answer": "how",
        "weight": 1,
    },
    {
        "id": 3,
        "question": "I have a room ___ under the name Minh.",
        "options": ["reservation", "passport", "receipt", "direction"],
        "answer": "reservation",
        "weight": 2,
    },
    {
        "id": 4,
        "question": "Could you tell me where the boarding gate ___?",
        "options": ["is", "are", "were", "be"],
        "answer": "is",
        "weight": 2,
    },
    {
        "id": 5,
        "question": "In my opinion, technology is driving rapid ___ in education.",
        "options": ["innovation", "schedule", "breakfast", "receipt"],
        "answer": "innovation",
        "weight": 3,
    },
    {
        "id": 6,
        "question": "Our teams ___ closely to deliver high-quality solutions for partners.",
        "options": ["collaborate", "welcome", "arrive", "greet"],
        "answer": "collaborate",
        "weight": 4,
    },
]


@router.get("/me", response_model=dict)
async def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    goal = await UserRepository(db).get_goal(current_user.id)
    return {
        "user": UserOut.model_validate(current_user).model_dump(),
        "learning_goal": LearningGoalOut.model_validate(goal).model_dump()
        if goal
        else {"daily_xp_target": 30, "daily_minutes_target": 15},
    }


@router.put("/me", response_model=dict)
async def update_my_profile(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = UserRepository(db)
    if payload.username and payload.username.lower() != current_user.username.lower():
        existing = await repo.get_by_username(payload.username)
        if existing and existing.id != current_user.id:
            raise ConflictError("Username đã được người khác sử dụng.")
        current_user.username = payload.username.strip()

    if payload.avatar_url is not None:
        current_user.avatar_url = payload.avatar_url

    goal = await repo.get_goal(current_user.id)
    if goal is None:
        goal = LearningGoal(user_id=current_user.id)
        db.add(goal)
        await db.flush()
    if payload.daily_xp_target is not None:
        goal.daily_xp_target = payload.daily_xp_target
    if payload.daily_minutes_target is not None:
        goal.daily_minutes_target = payload.daily_minutes_target

    await db.commit()
    await db.refresh(current_user)
    return {
        "user": UserOut.model_validate(current_user).model_dump(),
        "learning_goal": LearningGoalOut.model_validate(goal).model_dump(),
        "message": "Cập nhật hồ sơ thành công.",
    }


@router.get("/me/statistics")
async def get_my_statistics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    completed_lessons = int(
        (
            await db.execute(
                select(func.count(LessonProgress.id)).where(
                    LessonProgress.user_id == current_user.id,
                    LessonProgress.status == "COMPLETED",
                )
            )
        ).scalar_one()
        or 0
    )
    learned_vocab = int(
        (
            await db.execute(
                select(func.count(UserVocabProgress.id)).where(
                    UserVocabProgress.user_id == current_user.id,
                    UserVocabProgress.is_known.is_(True),
                )
            )
        ).scalar_one()
        or 0
    )
    total_minutes = int(
        (
            await db.execute(
                select(func.coalesce(func.sum(DailyActivity.study_minutes), 0)).where(
                    DailyActivity.user_id == current_user.id
                )
            )
        ).scalar_one()
        or 0
    )
    speaking_count = int(
        (
            await db.execute(
                select(func.count(SpeakingAttempt.id)).where(SpeakingAttempt.user_id == current_user.id)
            )
        ).scalar_one()
        or 0
    )
    writing_count = int(
        (
            await db.execute(
                select(func.count(WritingAttempt.id)).where(WritingAttempt.user_id == current_user.id)
            )
        ).scalar_one()
        or 0
    )
    return {
        "total_xp": current_user.total_xp,
        "current_streak": current_user.current_streak,
        "longest_streak": current_user.longest_streak,
        "current_level": current_user.current_level,
        "completed_lessons": completed_lessons,
        "learned_vocabularies": learned_vocab,
        "total_study_minutes": total_minutes,
        "speaking_attempts": speaking_count,
        "writing_attempts": writing_count,
    }


@router.get("/me/placement-test")
async def get_placement_test(current_user: User = Depends(get_current_user)):
    return {
        "questions": [
            {"id": q["id"], "question": q["question"], "options": q["options"]}
            for q in PLACEMENT_QUESTIONS
        ]
    }


@router.post("/me/placement-test")
async def submit_placement_test(
    payload: PlacementSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    ans_map = {item.question_id: item.answer.strip().lower() for item in payload.answers}
    earned_weight = 0
    correct_count = 0
    max_weight = sum(q["weight"] for q in PLACEMENT_QUESTIONS)

    for q in PLACEMENT_QUESTIONS:
        if ans_map.get(q["id"]) == q["answer"].lower():
            correct_count += 1
            earned_weight += q["weight"]

    ratio = earned_weight / max_weight if max_weight else 0
    if ratio >= 0.85:
        level = "B2"
    elif ratio >= 0.6:
        level = "B1"
    elif ratio >= 0.35:
        level = "A2"
    else:
        level = "A1"

    current_user.current_level = level
    if payload.mascot_id is not None:
        mascot = await GamificationRepository(db).get_mascot(payload.mascot_id)
        if not mascot:
            raise NotFoundError("Linh vật không tồn tại.")
        current_user.mascot_id = mascot.id
    if current_user.mascot_id is not None:
        current_user.onboarding_completed = True

    goal = await UserRepository(db).get_goal(current_user.id)
    if goal:
        if payload.daily_xp_target:
            goal.daily_xp_target = payload.daily_xp_target
        if payload.daily_minutes_target:
            goal.daily_minutes_target = payload.daily_minutes_target

    await db.commit()
    return {
        "assigned_level": level,
        "correct_count": correct_count,
        "total_questions": len(PLACEMENT_QUESTIONS),
        "message": f"Bạn được xếp vào trình độ {level}. Chúc bạn học tốt!",
    }
