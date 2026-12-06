"""Initial schema for English Communication Learning Platform

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-06
"""
from typing import Sequence, Union

from alembic import op
from sqlalchemy import inspect

from app.database.base import Base
import app.models  # noqa: F401

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, checkfirst=True)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind, checkfirst=True)
