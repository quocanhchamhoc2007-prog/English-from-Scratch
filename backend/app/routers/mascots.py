from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.database.connection import get_db
from app.models.mascot import UserMascotItem
from app.models.user import LearningGoal, User
from app.repositories.gamification_repo import GamificationRepository
from app.repositories.user_repo import UserRepository
from app.schemas.auth import MascotBrief, UserOut
from app.schemas.gamification import MascotItemOut, MascotSelectRequest

router = APIRouter(tags=["Mascots & Shop"])


@router.get("/api/mascots", response_model=List[MascotBrief])
async def list_mascots(db: AsyncSession = Depends(get_db)):
    mascots = await GamificationRepository(db).list_mascots()
    return [MascotBrief.model_validate(m) for m in mascots]


@router.post("/api/users/me/mascot")
async def select_my_mascot(
    payload: MascotSelectRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = GamificationRepository(db)
    mascot = await repo.get_mascot(payload.mascot_id)
    if not mascot:
        raise NotFoundError("Linh vật không tồn tại.")

    current_user.mascot_id = mascot.id
    current_user.onboarding_completed = True

    if payload.daily_xp_target is not None or payload.daily_minutes_target is not None:
        user_repo = UserRepository(db)
        goal = await user_repo.get_goal(current_user.id)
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
        "message": f"Bạn đã chọn linh vật {mascot.name}!",
    }


@router.get("/api/mascots/items", response_model=List[MascotItemOut])
async def list_mascot_items(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = GamificationRepository(db)
    items = await repo.list_mascot_items()
    owned_list = await repo.get_user_items(current_user.id)
    owned_map = {ui.item_id: ui for ui in owned_list}

    result: List[MascotItemOut] = []
    for item in items:
        ui = owned_map.get(item.id)
        result.append(
            MascotItemOut(
                id=item.id,
                name=item.name,
                description=item.description,
                image_url=item.image_url,
                item_type=item.item_type,
                price_xp=item.price_xp,
                css_class=item.css_class,
                owned=ui is not None,
                is_equipped=ui.is_equipped if ui else False,
            )
        )
    return result


@router.post("/api/mascots/items/{item_id}/purchase")
async def purchase_mascot_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = GamificationRepository(db)
    item = await repo.get_mascot_item(item_id)
    if not item:
        raise NotFoundError("Vật phẩm không tồn tại.")

    existing = await repo.get_user_item(current_user.id, item.id)
    if existing:
        raise ConflictError("Bạn đã sở hữu vật phẩm này rồi.")

    if current_user.total_xp < item.price_xp:
        raise ForbiddenError(
            f"Bạn không đủ XP để mở khóa '{item.name}'. Cần {item.price_xp} XP, hiện có {current_user.total_xp} XP."
        )

    current_user.total_xp -= item.price_xp
    db.add(UserMascotItem(user_id=current_user.id, item_id=item.id, is_equipped=True))
    await db.commit()
    return {
        "item_id": item.id,
        "remaining_xp": current_user.total_xp,
        "message": f"Đã mở khóa và trang bị '{item.name}'!",
    }


@router.post("/api/mascots/items/{item_id}/equip")
async def equip_mascot_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = GamificationRepository(db)
    user_item = await repo.get_user_item(current_user.id, item_id)
    if not user_item:
        raise ForbiddenError("Bạn chưa sở hữu vật phẩm này nên không thể trang bị.")

    user_item.is_equipped = not user_item.is_equipped
    await db.commit()
    return {
        "item_id": item_id,
        "is_equipped": user_item.is_equipped,
        "message": "Đã trang bị vật phẩm." if user_item.is_equipped else "Đã tháo vật phẩm.",
    }
