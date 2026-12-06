from datetime import datetime
from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import LearningGoal, RefreshToken, User


class UserRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, user_id: int) -> Optional[User]:
        res = await self.db.execute(select(User).where(User.id == user_id))
        return res.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        res = await self.db.execute(select(User).where(func.lower(User.username) == username.lower()))
        return res.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        res = await self.db.execute(select(User).where(func.lower(User.email) == email.lower()))
        return res.scalar_one_or_none()

    async def get_by_identifier(self, identifier: str) -> Optional[User]:
        ident = identifier.strip().lower()
        res = await self.db.execute(
            select(User).where(
                or_(func.lower(User.username) == ident, func.lower(User.email) == ident)
            )
        )
        return res.scalar_one_or_none()

    async def create_user(
        self,
        username: str,
        email: str,
        password_hash: str,
        role: str = "USER",
    ) -> User:
        user = User(
            username=username.strip(),
            email=email.strip().lower(),
            password_hash=password_hash,
            role=role,
            current_level="A1",
        )
        self.db.add(user)
        await self.db.flush()

        goal = LearningGoal(user_id=user.id, daily_xp_target=30, daily_minutes_target=15)
        self.db.add(goal)
        await self.db.flush()
        return user

    async def get_goal(self, user_id: int) -> Optional[LearningGoal]:
        res = await self.db.execute(select(LearningGoal).where(LearningGoal.user_id == user_id))
        return res.scalar_one_or_none()

    async def save_refresh_token(self, user_id: int, token_hash: str, expires_at: datetime) -> RefreshToken:
        rt = RefreshToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
        self.db.add(rt)
        await self.db.flush()
        return rt

    async def get_refresh_token(self, token_hash: str) -> Optional[RefreshToken]:
        res = await self.db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
        return res.scalar_one_or_none()

    async def revoke_all_user_tokens(self, user_id: int, revoked_at: datetime) -> None:
        res = await self.db.execute(
            select(RefreshToken).where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked_at.is_(None),
            )
        )
        for token in res.scalars().all():
            token.revoked_at = revoked_at
