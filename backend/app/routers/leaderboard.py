from datetime import timedelta
from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.gamification import DailyActivity
from app.models.user import User
from app.schemas.gamification import LeaderboardEntryOut, LeaderboardOut
from app.utils.timezone import today_vn

router = APIRouter(prefix="/api/leaderboard", tags=["Leaderboard"])


@router.get("/xp", response_model=LeaderboardOut)
async def leaderboard_xp(
    period: str = Query(default="all", pattern=r"^(all|week|month)$"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    today = today_vn()
    if period == "all":
        all_users = list(
            (
                await db.execute(
                    select(User)
                    .where(User.is_active.is_(True))
                    .order_by(desc(User.total_xp), desc(User.current_streak), User.id.asc())
                )
            )
            .scalars()
            .all()
        )
        ranked = [
            LeaderboardEntryOut(
                rank=idx + 1,
                user_id=u.id,
                username=u.username,
                avatar_url=u.avatar_url,
                mascot_name=u.mascot.name if u.mascot else None,
                mascot_code=u.mascot.code if u.mascot else None,
                current_level=u.current_level,
                value=u.total_xp,
                is_current_user=(u.id == current_user.id),
            )
            for idx, u in enumerate(all_users)
        ]
    else:
        days = 7 if period == "week" else 30
        start_date = today - timedelta(days=days - 1)
        xp_sub = (
            select(
                DailyActivity.user_id.label("uid"),
                func.coalesce(func.sum(DailyActivity.xp_earned), 0).label("period_xp"),
            )
            .where(DailyActivity.activity_date >= start_date)
            .group_by(DailyActivity.user_id)
            .subquery()
        )
        rows = (
            await db.execute(
                select(User, func.coalesce(xp_sub.c.period_xp, 0).label("pxp"))
                .outerjoin(xp_sub, xp_sub.c.uid == User.id)
                .where(User.is_active.is_(True))
                .order_by(desc("pxp"), desc(User.total_xp), User.id.asc())
            )
        ).all()
        ranked = [
            LeaderboardEntryOut(
                rank=idx + 1,
                user_id=u.id,
                username=u.username,
                avatar_url=u.avatar_url,
                mascot_name=u.mascot.name if u.mascot else None,
                mascot_code=u.mascot.code if u.mascot else None,
                current_level=u.current_level,
                value=int(pxp or 0),
                is_current_user=(u.id == current_user.id),
            )
            for idx, (u, pxp) in enumerate(rows)
        ]

    my_rank = next((e for e in ranked if e.is_current_user), None)
    return LeaderboardOut(
        type="xp",
        period=period,
        entries=ranked[offset : offset + limit],
        current_user_rank=my_rank,
        total_users=len(ranked),
    )


@router.get("/streak", response_model=LeaderboardOut)
async def leaderboard_streak(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    all_users = list(
        (
            await db.execute(
                select(User)
                .where(User.is_active.is_(True))
                .order_by(desc(User.current_streak), desc(User.longest_streak), desc(User.total_xp))
            )
        )
        .scalars()
        .all()
    )
    ranked: List[LeaderboardEntryOut] = [
        LeaderboardEntryOut(
            rank=idx + 1,
            user_id=u.id,
            username=u.username,
            avatar_url=u.avatar_url,
            mascot_name=u.mascot.name if u.mascot else None,
            mascot_code=u.mascot.code if u.mascot else None,
            current_level=u.current_level,
            value=u.current_streak,
            is_current_user=(u.id == current_user.id),
        )
        for idx, u in enumerate(all_users)
    ]
    my_rank = next((e for e in ranked if e.is_current_user), None)
    return LeaderboardOut(
        type="streak",
        period="all",
        entries=ranked[offset : offset + limit],
        current_user_rank=my_rank,
        total_users=len(ranked),
    )
