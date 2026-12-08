"""baseline

Revision ID: c4e6b910ab85
Revises:
Create Date: 2026-08-27 16:12:34.271171

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "c4e6b910ab85"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Register the existing database schema as the Alembic baseline."""
    pass


def downgrade() -> None:
    """Baseline has no schema changes to reverse."""
    pass
