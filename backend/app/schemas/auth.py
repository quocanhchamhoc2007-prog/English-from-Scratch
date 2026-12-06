from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)
    confirm_password: str = Field(..., min_length=8, max_length=72)


class LoginRequest(BaseModel):
    identifier: str = Field(..., min_length=3, max_length=120)
    password: str = Field(..., min_length=1, max_length=72)


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., min_length=10)


class LogoutRequest(BaseModel):
    refresh_token: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=72)
    new_password: str = Field(..., min_length=8, max_length=72)
    confirm_password: str = Field(..., min_length=8, max_length=72)


class MascotBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    description: str
    avatar_url: str


class LearningGoalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    daily_xp_target: int
    daily_minutes_target: int


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: str
    is_active: bool
    avatar_url: Optional[str] = None
    mascot_id: Optional[int] = None
    mascot: Optional[MascotBrief] = None
    current_level: str
    total_xp: int
    current_streak: int
    longest_streak: int
    last_study_date: Optional[date] = None
    onboarding_completed: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class UpdateProfileRequest(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    avatar_url: Optional[str] = Field(None, max_length=255)
    daily_xp_target: Optional[int] = Field(None, ge=10, le=500)
    daily_minutes_target: Optional[int] = Field(None, ge=5, le=240)

    @field_validator("avatar_url")
    @classmethod
    def check_avatar_url(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v.strip() == "":
            return None
        return v


class PlacementAnswerItem(BaseModel):
    question_id: int
    answer: str


class PlacementSubmitRequest(BaseModel):
    answers: list[PlacementAnswerItem]
    mascot_id: Optional[int] = None
    daily_xp_target: Optional[int] = Field(None, ge=10, le=500)
    daily_minutes_target: Optional[int] = Field(None, ge=5, le=240)
