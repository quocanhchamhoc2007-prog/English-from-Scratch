from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class AdminUserUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    role: Optional[str] = Field(None, pattern=r"^(USER|ADMIN)$")
    current_level: Optional[str] = Field(None, pattern=r"^(A1|A2|B1|B2)$")


class AdminLevelCreateRequest(BaseModel):
    code: str = Field(..., min_length=2, max_length=10)
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    order_index: int = Field(..., ge=1)
    required_prev_completion_pct: int = Field(default=50, ge=0, le=100)


class AdminLevelUpdateRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = None
    order_index: Optional[int] = Field(None, ge=1)
    required_prev_completion_pct: Optional[int] = Field(None, ge=0, le=100)


class AdminTopicCreateRequest(BaseModel):
    level_id: int
    title: str = Field(..., min_length=2, max_length=150)
    title_vi: str = Field(..., min_length=2, max_length=150)
    description: Optional[str] = None
    icon: str = Field(default="book", max_length=50)
    order_index: int = Field(default=1, ge=1)
    is_published: bool = True


class AdminTopicUpdateRequest(BaseModel):
    level_id: Optional[int] = None
    title: Optional[str] = Field(None, min_length=2, max_length=150)
    title_vi: Optional[str] = Field(None, min_length=2, max_length=150)
    description: Optional[str] = None
    icon: Optional[str] = Field(None, max_length=50)
    order_index: Optional[int] = Field(None, ge=1)
    is_published: Optional[bool] = None


class AdminLessonCreateRequest(BaseModel):
    topic_id: int
    title: str = Field(..., min_length=2, max_length=180)
    description: Optional[str] = None
    order_index: int = Field(default=1, ge=1)
    estimated_minutes: int = Field(default=15, ge=1, le=180)
    xp_reward: int = Field(default=20, ge=5, le=200)
    is_published: bool = True


class AdminLessonUpdateRequest(BaseModel):
    topic_id: Optional[int] = None
    title: Optional[str] = Field(None, min_length=2, max_length=180)
    description: Optional[str] = None
    order_index: Optional[int] = Field(None, ge=1)
    estimated_minutes: Optional[int] = Field(None, ge=1, le=180)
    xp_reward: Optional[int] = Field(None, ge=5, le=200)
    is_published: Optional[bool] = None


class AdminQuestionCreateRequest(BaseModel):
    lesson_id: int
    skill_type: str = Field(..., pattern=r"^(VOCABULARY|LISTENING|SPEAKING|WRITING)$")
    question_type: str = Field(..., min_length=2, max_length=50)
    question_content: str = Field(..., min_length=2)
    options_json: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    audio_url: Optional[str] = None
    image_url: Optional[str] = None
    order_index: int = Field(default=1, ge=1)


class AdminQuestionUpdateRequest(BaseModel):
    skill_type: Optional[str] = Field(None, pattern=r"^(VOCABULARY|LISTENING|SPEAKING|WRITING)$")
    question_type: Optional[str] = Field(None, min_length=2, max_length=50)
    question_content: Optional[str] = Field(None, min_length=2)
    options_json: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    audio_url: Optional[str] = None
    image_url: Optional[str] = None
    order_index: Optional[int] = Field(None, ge=1)


class AdminVocabCreateRequest(BaseModel):
    topic_id: int
    lesson_id: Optional[int] = None
    word: str = Field(..., min_length=1, max_length=120)
    ipa: str = Field(..., min_length=1, max_length=120)
    part_of_speech: str = Field(..., min_length=1, max_length=50)
    meaning_vi: str = Field(..., min_length=1, max_length=255)
    image_url: str = Field(default="/assets/images/vocab/default.svg", max_length=255)
    audio_url: Optional[str] = None
    collocations_json: Optional[List[str]] = None
    example_en: Optional[str] = None
    example_vi: Optional[str] = None


class AdminVocabUpdateRequest(BaseModel):
    topic_id: Optional[int] = None
    lesson_id: Optional[int] = None
    word: Optional[str] = Field(None, min_length=1, max_length=120)
    ipa: Optional[str] = Field(None, min_length=1, max_length=120)
    part_of_speech: Optional[str] = Field(None, min_length=1, max_length=50)
    meaning_vi: Optional[str] = Field(None, min_length=1, max_length=255)
    image_url: Optional[str] = Field(None, max_length=255)
    audio_url: Optional[str] = None
    collocations_json: Optional[List[str]] = None


class AdminReportResolveRequest(BaseModel):
    status: str = Field(..., pattern=r"^(RESOLVED|DISMISSED)$")
    hide_target: bool = True


class AdminPostModerationRequest(BaseModel):
    is_hidden: bool
