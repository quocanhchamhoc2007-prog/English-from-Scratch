from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.services.dashboard_service import DashboardService
from app.services.learning_service import LearningService

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("")
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await DashboardService(db).get_dashboard(current_user)


@router.get("/activity")
async def get_dashboard_activity(
    days: int = Query(default=14, ge=7, le=60),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    activities = await DashboardService(db).get_recent_activities(current_user.id, days=days)
    return {"days": days, "activities": activities}


@router.get("/progress")
async def get_dashboard_progress(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    levels = await LearningService(db).get_levels_with_progress(current_user)
    achievements = await DashboardService(db).get_achievements_status(current_user.id)
    return {
        "levels": [l.model_dump() for l in levels],
        "achievements": achievements,
    }
