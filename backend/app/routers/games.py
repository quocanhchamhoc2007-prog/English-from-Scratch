import random
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import XP_REWARDS
from app.core.dependencies import get_current_user
from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError, ValidationAppError
from app.database.connection import get_db
from app.models.gamification import SpeedMatchSession
from app.models.user import User
from app.repositories.gamification_repo import GamificationRepository
from app.repositories.vocab_repo import VocabularyRepository
from app.schemas.gamification import (
    SpeedMatchEnglishItem,
    SpeedMatchLeaderboardEntry,
    SpeedMatchResultOut,
    SpeedMatchStartOut,
    SpeedMatchSubmitRequest,
    SpeedMatchVietnameseItem,
)
from app.services.gamification_service import GamificationService
from app.utils.timezone import utc_now_naive

router = APIRouter(prefix="/api/games/speed-match", tags=["Mini-game Speed Match"])


@router.get("", response_model=SpeedMatchStartOut)
async def start_speed_match(
    topic_id: Optional[int] = Query(default=None),
    count: int = Query(default=6, ge=4, le=8),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    vocabs = await VocabularyRepository(db).list_vocabularies(topic_id=topic_id, limit=100)
    if len(vocabs) < 4:
        vocabs = await VocabularyRepository(db).list_vocabularies(limit=100)
    if len(vocabs) < 2:
        raise ValidationAppError("Chưa đủ từ vựng để bắt đầu trò chơi.")

    rng = random.SystemRandom()
    selected = rng.sample(vocabs, k=min(count, len(vocabs)))
    pairs = [
        {"vocab_id": v.id, "word": v.word, "meaning_vi": v.meaning_vi}
        for v in selected
    ]
    session_token = uuid.uuid4().hex
    session = SpeedMatchSession(
        session_token=session_token,
        user_id=current_user.id,
        pairs_json=pairs,
        started_at=utc_now_naive(),
    )
    db.add(session)
    await db.commit()

    en_items = [SpeedMatchEnglishItem(vocab_id=p["vocab_id"], word=p["word"]) for p in pairs]
    vi_items = [
        SpeedMatchVietnameseItem(option_id=uuid.uuid4().hex[:8], meaning_vi=p["meaning_vi"])
        for p in pairs
    ]
    rng.shuffle(en_items)
    rng.shuffle(vi_items)

    return SpeedMatchStartOut(
        session_token=session_token,
        english_items=en_items,
        vietnamese_items=vi_items,
        total_pairs=len(pairs),
    )


@router.post("/submit", response_model=SpeedMatchResultOut)
async def submit_speed_match(
    payload: SpeedMatchSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    gamif_repo = GamificationRepository(db)
    session = await gamif_repo.get_speed_match_session(payload.session_token)
    if not session:
        raise NotFoundError("Phiên chơi không tồn tại.")
    if session.user_id != current_user.id:
        raise ForbiddenError("Phiên chơi không thuộc về tài khoản của bạn.")
    if session.submitted_at is not None:
        raise ConflictError("Phiên chơi này đã được nộp trước đó.")

    now = utc_now_naive()
    elapsed = max(1.0, (now - session.started_at).total_seconds())
    expected_map = {p["vocab_id"]: p["meaning_vi"].strip().lower() for p in session.pairs_json}

    seen_vocab_ids = set()
    correct_pairs = 0
    for m in payload.matches:
        if m.vocab_id in seen_vocab_ids:
            continue
        seen_vocab_ids.add(m.vocab_id)
        if expected_map.get(m.vocab_id) == m.matched_meaning.strip().lower():
            correct_pairs += 1

    total_pairs = len(session.pairs_json)
    # Server-calculated score and XP (max 15 XP)
    accuracy = correct_pairs / total_pairs if total_pairs else 0.0
    time_bonus = max(0, int(60 - min(elapsed, 60)) * 5) if correct_pairs == total_pairs else 0
    score = correct_pairs * 100 + time_bonus

    raw_xp = int(round(accuracy * 10))
    if correct_pairs == total_pairs and elapsed <= 45:
        raw_xp += 5
    xp_awarded = min(XP_REWARDS["SPEED_MATCH_MAX"], raw_xp)

    session.submitted_at = now
    session.duration_seconds = round(elapsed, 2)
    session.correct_pairs = correct_pairs
    session.score = score
    session.xp_awarded = xp_awarded

    gamif = GamificationService(db)
    actual_xp = await gamif.award_xp(current_user, xp_awarded, study_minutes=2)
    await gamif.check_and_unlock_achievements(current_user)
    await db.commit()

    personal_best = await gamif_repo.get_personal_best_speed_match(current_user.id)
    return SpeedMatchResultOut(
        correct_pairs=correct_pairs,
        total_pairs=total_pairs,
        duration_seconds=round(elapsed, 2),
        score=score,
        xp_awarded=actual_xp,
        personal_best_score=max(personal_best, score),
        total_xp=current_user.total_xp,
    )


@router.get("/leaderboard", response_model=List[SpeedMatchLeaderboardEntry])
async def speed_match_leaderboard(
    limit: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(
            User.username,
            User.avatar_url,
            func.max(SpeedMatchSession.score).label("best_score"),
            func.min(SpeedMatchSession.duration_seconds).label("best_duration"),
        )
        .join(User, User.id == SpeedMatchSession.user_id)
        .where(SpeedMatchSession.submitted_at.is_not(None))
        .group_by(User.id, User.username, User.avatar_url)
        .order_by(desc("best_score"), "best_duration")
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    return [
        SpeedMatchLeaderboardEntry(
            rank=idx + 1,
            username=r.username,
            avatar_url=r.avatar_url,
            best_score=int(r.best_score or 0),
            best_duration=float(r.best_duration or 0.0),
        )
        for idx, r in enumerate(rows)
    ]
