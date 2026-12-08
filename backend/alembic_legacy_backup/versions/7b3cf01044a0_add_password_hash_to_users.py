"""add password hash to users

Revision ID: 7b3cf01044a0
Revises: 11ff8e6f7a56
Create Date: 2026-09-23 09:20:44.478452
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "7b3cf01044a0"
down_revision: Union[str, Sequence[str], None] = "11ff8e6f7a56"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("password_hash", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "password_hash")
