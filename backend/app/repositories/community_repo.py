from typing import List, Optional, Tuple

from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.community import ForumComment, ForumPost, ForumReport, UserLike


class CommunityRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_posts(
        self,
        level_tag: Optional[str] = None,
        search: Optional[str] = None,
        include_hidden: bool = False,
        page: int = 1,
        page_size: int = 15,
    ) -> Tuple[List[ForumPost], int]:
        stmt = select(ForumPost)
        count_stmt = select(func.count(ForumPost.id))
        if not include_hidden:
            stmt = stmt.where(ForumPost.is_hidden.is_(False))
            count_stmt = count_stmt.where(ForumPost.is_hidden.is_(False))
        if level_tag and level_tag.upper() != "ALL":
            stmt = stmt.where(ForumPost.level_tag == level_tag.upper())
            count_stmt = count_stmt.where(ForumPost.level_tag == level_tag.upper())
        if search:
            pat = f"%{search.strip().lower()}%"
            cond = or_(
                func.lower(ForumPost.title).like(pat),
                func.lower(ForumPost.content).like(pat),
            )
            stmt = stmt.where(cond)
            count_stmt = count_stmt.where(cond)

        total = int((await self.db.execute(count_stmt)).scalar_one() or 0)
        stmt = stmt.order_by(desc(ForumPost.created_at)).offset((page - 1) * page_size).limit(page_size)
        items = list((await self.db.execute(stmt)).scalars().all())
        return items, total

    async def get_post(self, post_id: int) -> Optional[ForumPost]:
        res = await self.db.execute(select(ForumPost).where(ForumPost.id == post_id))
        return res.scalar_one_or_none()

    async def get_liked_post_ids(self, user_id: int, post_ids: List[int]) -> set[int]:
        if not post_ids:
            return set()
        res = await self.db.execute(
            select(UserLike.post_id).where(
                UserLike.user_id == user_id,
                UserLike.post_id.in_(post_ids),
            )
        )
        return set(res.scalars().all())

    async def get_like(self, user_id: int, post_id: int) -> Optional[UserLike]:
        res = await self.db.execute(
            select(UserLike).where(UserLike.user_id == user_id, UserLike.post_id == post_id)
        )
        return res.scalar_one_or_none()

    async def list_comments(self, post_id: int, include_hidden: bool = False) -> List[ForumComment]:
        stmt = select(ForumComment).where(ForumComment.post_id == post_id)
        if not include_hidden:
            stmt = stmt.where(ForumComment.is_hidden.is_(False))
        stmt = stmt.order_by(ForumComment.created_at.asc())
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_comment(self, comment_id: int) -> Optional[ForumComment]:
        res = await self.db.execute(select(ForumComment).where(ForumComment.id == comment_id))
        return res.scalar_one_or_none()

    async def list_reports(self, status: Optional[str] = None) -> List[ForumReport]:
        stmt = select(ForumReport).order_by(desc(ForumReport.created_at))
        if status:
            stmt = stmt.where(ForumReport.status == status.upper())
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_report(self, report_id: int) -> Optional[ForumReport]:
        res = await self.db.execute(select(ForumReport).where(ForumReport.id == report_id))
        return res.scalar_one_or_none()
