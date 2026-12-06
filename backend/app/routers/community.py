from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.core.exceptions import ForbiddenError, NotFoundError, ValidationAppError
from app.database.connection import get_db
from app.models.community import ForumComment, ForumPost, ForumReport, UserLike
from app.models.user import User
from app.repositories.community_repo import CommunityRepository
from app.schemas.community import (
    AuthorBrief,
    CommentCreateRequest,
    CommentOut,
    PostCreateRequest,
    PostListResponse,
    PostOut,
    PostUpdateRequest,
    ReportCreateRequest,
)
from app.utils.sanitizer import sanitize_text

router = APIRouter(prefix="/api/forum", tags=["Community Forum"])


def _to_post_out(post: ForumPost, liked_by_me: bool) -> PostOut:
    author = post.author
    return PostOut(
        id=post.id,
        level_tag=post.level_tag,
        title=post.title,
        content=post.content,
        likes_count=post.likes_count,
        comments_count=post.comments_count,
        is_hidden=post.is_hidden,
        liked_by_me=liked_by_me,
        author=AuthorBrief(
            id=author.id,
            username=author.username,
            avatar_url=author.avatar_url,
            current_level=author.current_level,
        ),
        created_at=post.created_at,
        updated_at=post.updated_at,
    )


def _to_comment_out(comment: ForumComment) -> CommentOut:
    author = comment.author
    return CommentOut(
        id=comment.id,
        post_id=comment.post_id,
        content=comment.content,
        is_hidden=comment.is_hidden,
        author=AuthorBrief(
            id=author.id,
            username=author.username,
            avatar_url=author.avatar_url,
            current_level=author.current_level,
        ),
        created_at=comment.created_at,
    )


@router.get("/posts", response_model=PostListResponse)
async def list_posts(
    level_tag: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=15, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = CommunityRepository(db)
    posts, total = await repo.list_posts(
        level_tag=level_tag,
        search=search,
        include_hidden=False,
        page=page,
        page_size=page_size,
    )
    liked_ids = await repo.get_liked_post_ids(current_user.id, [p.id for p in posts])
    return PostListResponse(
        items=[_to_post_out(p, p.id in liked_ids) for p in posts],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("/posts", response_model=PostOut, status_code=status.HTTP_201_CREATED)
async def create_post(
    payload: PostCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    clean_title = sanitize_text(payload.title)
    clean_content = sanitize_text(payload.content)
    if len(clean_title) < 3 or len(clean_content) < 5:
        raise ValidationAppError("Tiêu đề hoặc nội dung bài viết quá ngắn hoặc chứa ký tự không hợp lệ.")

    post = ForumPost(
        user_id=current_user.id,
        level_tag=payload.level_tag,
        title=clean_title,
        content=clean_content,
    )
    db.add(post)
    await db.commit()
    await db.refresh(post)
    return _to_post_out(post, liked_by_me=False)


@router.get("/posts/{post_id}", response_model=PostOut)
async def get_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = CommunityRepository(db)
    post = await repo.get_post(post_id)
    if not post or (post.is_hidden and current_user.role != "ADMIN"):
        raise NotFoundError("Không tìm thấy bài viết.")
    liked = await repo.get_like(current_user.id, post.id)
    return _to_post_out(post, liked is not None)


@router.put("/posts/{post_id}", response_model=PostOut)
async def update_post(
    post_id: int,
    payload: PostUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = CommunityRepository(db)
    post = await repo.get_post(post_id)
    if not post:
        raise NotFoundError("Không tìm thấy bài viết.")
    if post.user_id != current_user.id and current_user.role != "ADMIN":
        raise ForbiddenError("Bạn chỉ có thể chỉnh sửa bài viết của chính mình.")

    if payload.level_tag is not None:
        post.level_tag = payload.level_tag
    if payload.title is not None:
        post.title = sanitize_text(payload.title)
    if payload.content is not None:
        post.content = sanitize_text(payload.content)

    await db.commit()
    await db.refresh(post)
    liked = await repo.get_like(current_user.id, post.id)
    return _to_post_out(post, liked is not None)


@router.delete("/posts/{post_id}")
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    post = await CommunityRepository(db).get_post(post_id)
    if not post:
        raise NotFoundError("Không tìm thấy bài viết.")
    if post.user_id != current_user.id and current_user.role != "ADMIN":
        raise ForbiddenError("Bạn chỉ có thể xóa bài viết của chính mình.")

    await db.delete(post)
    await db.commit()
    return {"message": "Đã xóa bài viết."}


@router.post("/posts/{post_id}/like")
async def like_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = CommunityRepository(db)
    post = await repo.get_post(post_id)
    if not post or post.is_hidden:
        raise NotFoundError("Không tìm thấy bài viết.")

    existing = await repo.get_like(current_user.id, post.id)
    if not existing:
        db.add(UserLike(user_id=current_user.id, post_id=post.id))
        post.likes_count += 1
        await db.commit()

    return {"post_id": post.id, "likes_count": post.likes_count, "liked_by_me": True}


@router.delete("/posts/{post_id}/like")
async def unlike_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = CommunityRepository(db)
    post = await repo.get_post(post_id)
    if not post:
        raise NotFoundError("Không tìm thấy bài viết.")

    existing = await repo.get_like(current_user.id, post.id)
    if existing:
        await db.delete(existing)
        post.likes_count = max(0, post.likes_count - 1)
        await db.commit()

    return {"post_id": post.id, "likes_count": post.likes_count, "liked_by_me": False}


@router.get("/posts/{post_id}/comments", response_model=List[CommentOut])
async def list_comments(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = CommunityRepository(db)
    post = await repo.get_post(post_id)
    if not post or (post.is_hidden and current_user.role != "ADMIN"):
        raise NotFoundError("Không tìm thấy bài viết.")
    comments = await repo.list_comments(post_id, include_hidden=False)
    return [_to_comment_out(c) for c in comments]


@router.post("/posts/{post_id}/comments", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
async def create_comment(
    post_id: int,
    payload: CommentCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = CommunityRepository(db)
    post = await repo.get_post(post_id)
    if not post or post.is_hidden:
        raise NotFoundError("Không tìm thấy bài viết.")

    clean_content = sanitize_text(payload.content)
    if not clean_content:
        raise ValidationAppError("Nội dung bình luận không hợp lệ.")

    comment = ForumComment(post_id=post.id, user_id=current_user.id, content=clean_content)
    db.add(comment)
    post.comments_count += 1
    await db.commit()
    await db.refresh(comment)
    return _to_comment_out(comment)


@router.delete("/comments/{comment_id}")
async def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    repo = CommunityRepository(db)
    comment = await repo.get_comment(comment_id)
    if not comment:
        raise NotFoundError("Không tìm thấy bình luận.")
    if comment.user_id != current_user.id and current_user.role != "ADMIN":
        raise ForbiddenError("Bạn chỉ có thể xóa bình luận của chính mình.")

    post = await repo.get_post(comment.post_id)
    await db.delete(comment)
    if post:
        post.comments_count = max(0, post.comments_count - 1)
    await db.commit()
    return {"message": "Đã xóa bình luận."}


@router.post("/reports", status_code=status.HTTP_201_CREATED)
async def create_report(
    payload: ReportCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if payload.post_id is None and payload.comment_id is None:
        raise ValidationAppError("Cần chỉ định bài viết hoặc bình luận muốn báo cáo.")

    report = ForumReport(
        reporter_id=current_user.id,
        post_id=payload.post_id,
        comment_id=payload.comment_id,
        reason=sanitize_text(payload.reason),
    )
    db.add(report)
    await db.commit()
    return {"message": "Đã gửi báo cáo vi phạm cho quản trị viên."}
