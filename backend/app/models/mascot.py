from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Mascot(Base):
    __tablename__ = "mascots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    avatar_url: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())


class MascotItem(Base):
    __tablename__ = "mascot_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    image_url: Mapped[str] = mapped_column(String(255), nullable=False)
    item_type: Mapped[str] = mapped_column(
        Enum("OUTFIT", "ACCESSORY", "CROWN", name="mascot_item_type_enum"),
        nullable=False,
    )
    price_xp: Mapped[int] = mapped_column(Integer, nullable=False, default=50)
    css_class: Mapped[str] = mapped_column(String(64), nullable=False)


class UserMascotItem(Base):
    __tablename__ = "user_mascot_items"
    __table_args__ = (UniqueConstraint("user_id", "item_id", name="uq_user_mascot_item"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    item_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("mascot_items.id", ondelete="CASCADE"), nullable=False
    )
    purchased_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    is_equipped: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    item = relationship("MascotItem", lazy="joined")
