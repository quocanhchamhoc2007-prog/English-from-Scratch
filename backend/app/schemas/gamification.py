from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class MascotSelectRequest(BaseModel):
    mascot_id: int
    daily_xp_target: Optional[int] = Field(None, ge=10, le=500)
    daily_minutes_target: Optional[int] = Field(None, ge=5, le=240)


class MascotItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    image_url: str
    item_type: str
    price_xp: int
    css_class: str
    owned: bool = False
    is_equipped: bool = False


class SpeedMatchEnglishItem(BaseModel):
    vocab_id: int
    word: str


class SpeedMatchVietnameseItem(BaseModel):
    option_id: str
    meaning_vi: str


class SpeedMatchStartOut(BaseModel):
    session_token: str
    english_items: List[SpeedMatchEnglishItem]
    vietnamese_items: List[SpeedMatchVietnameseItem]
    total_pairs: int


class SpeedMatchPairSubmission(BaseModel):
    vocab_id: int
    matched_meaning: str = Field(..., max_length=255)


class SpeedMatchSubmitRequest(BaseModel):
    session_token: str = Field(..., min_length=10, max_length=64)
    matches: List[SpeedMatchPairSubmission] = Field(..., min_length=1)


class SpeedMatchResultOut(BaseModel):
    correct_pairs: int
    total_pairs: int
    duration_seconds: float
    score: int
    xp_awarded: int
    personal_best_score: int
    total_xp: int


class SpeedMatchLeaderboardEntry(BaseModel):
    rank: int
    username: str
    avatar_url: Optional[str] = None
    best_score: int
    best_duration: float


class AchievementOut(BaseModel):
    code: str
    title: str
    description: str
    unlocked: bool
    unlocked_at: Optional[datetime] = None


class DailyActivityOut(BaseModel):
    activity_date: date
    xp_earned: int
    study_minutes: int
    completed_lessons: int


class LeaderboardEntryOut(BaseModel):
    rank: int
    user_id: int
    username: str
    avatar_url: Optional[str] = None
    mascot_name: Optional[str] = None
    mascot_code: Optional[str] = None
    current_level: str
    value: int
    is_current_user: bool = False


class LeaderboardOut(BaseModel):
    type: str
    period: str
    entries: List[LeaderboardEntryOut]
    current_user_rank: Optional[LeaderboardEntryOut] = None
    total_users: int
