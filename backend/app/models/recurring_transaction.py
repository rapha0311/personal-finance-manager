from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    Boolean,
    Date,
)

from sqlalchemy.orm import relationship

from app.database.connection import Base


class RecurringTransaction(Base):

    __tablename__ = "recurring_transactions"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    title = Column(
        String,
        nullable=False,
    )

    amount = Column(
        Float,
        nullable=False,
    )

    transaction_type = Column(
        String,
        nullable=False,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=True,
    )

    start_date = Column(
        Date,
        nullable=True,
    )

    end_date = Column(
        Date,
        nullable=True,
    )

    frequency = Column(
        String,
        nullable=True,
    )

    next_execution = Column(
        Date,
        nullable=False,
    )

    active = Column(
        Boolean,
        default=True,
    nullable=False,
    )

    last_generated = Column(
        Date,
        nullable=True,
    )

    user = relationship(
        "User",
        back_populates="recurring_transactions",
    )

    category = relationship(
        "Category",
    )
