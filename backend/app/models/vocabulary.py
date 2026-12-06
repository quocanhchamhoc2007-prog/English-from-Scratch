from datetime import date, datetime
from typing import Optional

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Vocabulary(Base):
    __tablename__ = "vocabularies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True
    )
    lesson_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True, index=True
    )
    word: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    ipa: Mapped[str] = mapped_column(String(120), nullable=False)
    part_of_speech: Mapped[str] = mapped_column(String(50), nullable=False)
    meaning_vi: Mapped[str] = mapped_column(String(255), nullable=False)
    image_url: Mapped[str] = mapped_column(
        String(255), nullable=False, default="/assets/images/vocab/default.svg"
    )
    audio_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    collocations_json: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

    examples = relationship("VocabularyExample", back_populates="vocabulary", cascade="all, delete-orphan", lazy="selectin")


class VocabularyExample(Base):
    __tablename__ = "vocabulary_examples"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    vocabulary_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("vocabularies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sentence_en: Mapped[str] = mapped_column(Text, nullable=False)
    sentence_vi: Mapped[str] = mapped_column(Text, nullable=False)
    audio_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    vocabulary = relationship("Vocabulary", back_populates="examples")


class UserVocabProgress(Base):
    __tablename__ = "user_vocab_progress"
    __table_args__ = (UniqueConstraint("user_id", "vocabulary_id", name="uq_user_vocab"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    vocabulary_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("vocabularies.id", ondelete="CASCADE"), nullable=False
    )
    mastery_level: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    wrong_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    correct_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_known: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    next_review_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    last_reviewed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

    vocabulary = relationship("Vocabulary", lazy="joined")
