from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class PostCreateRequest(BaseModel):
    level_tag: str = Field(default="GENERAL", pattern=r"^(A1|A2|B1|B2|GENERAL)$")
    title: str = Field(..., min_length=3, max_length=200)
    content: str = Field(..., min_length=5, max_length=5000)


class PostUpdateRequest(BaseModel):
    level_tag: Optional[str] = Field(None, pattern=r"^(A1|A2|B1|B2|GENERAL)$")
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    content: Optional[str] = Field(None, min_length=5, max_length=5000)


class AuthorBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    avatar_url: Optional[str] = None
    current_level: str


class PostOut(BaseModel):
    id: int
    level_tag: str
    title: str
    content: str
    likes_count: int
    comments_count: int
    is_hidden: bool
    liked_by_me: bool = False
    author: AuthorBrief
    created_at: datetime
    updated_at: datetime


class PostListResponse(BaseModel):
    items: List[PostOut]
    total: int
    page: int
    page_size: int


class CommentCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)


class CommentOut(BaseModel):
    id: int
    post_id: int
    content: str
    is_hidden: bool
    author: AuthorBrief
    created_at: datetime


class ReportCreateRequest(BaseModel):
    post_id: Optional[int] = None
    comment_id: Optional[int] = None
    reason: str = Field(..., min_length=3, max_length=255)
