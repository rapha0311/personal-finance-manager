"""add user ownership

Revision ID: 11ff8e6f7a56
Revises: c4e6b910ab85
Create Date: 2026-09-22 10:16:51.841103

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "11ff8e6f7a56"
down_revision: Union[str, Sequence[str], None] = "c4e6b910ab85"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add user ownership to existing financial data."""

    # ---------------------------------------------------------
    # 1. Add user_id columns and foreign keys
    # ---------------------------------------------------------

    with op.batch_alter_table("bills", schema=None) as batch_op:
        batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            "fk_bills_user_id",
            "users",
            ["user_id"],
            ["id"],
        )

    with op.batch_alter_table("categories", schema=None) as batch_op:
        batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            "fk_categories_user_id",
            "users",
            ["user_id"],
            ["id"],
        )

    with op.batch_alter_table("goals", schema=None) as batch_op:
        batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            "fk_goals_user_id",
            "users",
            ["user_id"],
            ["id"],
        )

    with op.batch_alter_table(
        "recurring_transactions",
        schema=None,
    ) as batch_op:
        batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            "fk_recurring_transactions_user_id",
            "users",
            ["user_id"],
            ["id"],
        )

    with op.batch_alter_table("transactions", schema=None) as batch_op:
        batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            "fk_transactions_user_id",
            "users",
            ["user_id"],
            ["id"],
        )

    # ---------------------------------------------------------
    # 2. Create a legacy user for the existing test data
    # ---------------------------------------------------------

    users_table = sa.table(
        "users",
        sa.column("id", sa.Integer),
        sa.column("name", sa.String),
        sa.column("email", sa.String),
    )

    connection = op.get_bind()

    existing_user = connection.execute(
        sa.select(users_table.c.id).where(users_table.c.email == "legacy@local")
    ).first()

    if existing_user is None:
        connection.execute(
            users_table.insert().values(
                name="Usuário legado",
                email="legacy@local",
            )
        )

    legacy_user = connection.execute(
        sa.select(users_table.c.id).where(users_table.c.email == "legacy@local")
    ).first()

    legacy_user_id = legacy_user[0]

    # ---------------------------------------------------------
    # 3. Associate all existing financial data with
    #    the legacy user
    # ---------------------------------------------------------

    connection.execute(
        sa.text("""
            UPDATE categories
            SET user_id = :user_id
            WHERE user_id IS NULL
            """),
        {"user_id": legacy_user_id},
    )

    connection.execute(
        sa.text("""
            UPDATE transactions
            SET user_id = :user_id
            WHERE user_id IS NULL
            """),
        {"user_id": legacy_user_id},
    )

    connection.execute(
        sa.text("""
            UPDATE goals
            SET user_id = :user_id
            WHERE user_id IS NULL
            """),
        {"user_id": legacy_user_id},
    )

    connection.execute(
        sa.text("""
            UPDATE recurring_transactions
            SET user_id = :user_id
            WHERE user_id IS NULL
            """),
        {"user_id": legacy_user_id},
    )

    connection.execute(
        sa.text("""
            UPDATE bills
            SET user_id = :user_id
            WHERE user_id IS NULL
            """),
        {"user_id": legacy_user_id},
    )


def downgrade() -> None:
    """Remove user ownership columns and foreign keys."""

    with op.batch_alter_table("transactions", schema=None) as batch_op:
        batch_op.drop_constraint(
            "fk_transactions_user_id",
            type_="foreignkey",
        )
        batch_op.drop_column("user_id")

    with op.batch_alter_table(
        "recurring_transactions",
        schema=None,
    ) as batch_op:
        batch_op.drop_constraint(
            "fk_recurring_transactions_user_id",
            type_="foreignkey",
        )
        batch_op.drop_column("user_id")

    with op.batch_alter_table("goals", schema=None) as batch_op:
        batch_op.drop_constraint(
            "fk_goals_user_id",
            type_="foreignkey",
        )
        batch_op.drop_column("user_id")

    with op.batch_alter_table("categories", schema=None) as batch_op:
        batch_op.drop_constraint(
            "fk_categories_user_id",
            type_="foreignkey",
        )
        batch_op.drop_column("user_id")

    with op.batch_alter_table("bills", schema=None) as batch_op:
        batch_op.drop_constraint(
            "fk_bills_user_id",
            type_="foreignkey",
        )
        batch_op.drop_column("user_id")
