from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    Date,
    ForeignKey,
)

from sqlalchemy.orm import relationship

from app.database.connection import Base


class Goal(Base):

    __tablename__ = "goals"

    id = Column(
        Integer,
        primary_key=True,
    )

    title = Column(
        String,
        nullable=False,
    )

    target_amount = Column(
        Float,
        nullable=False,
    )

    target_date = Column(
        Date,
        nullable=True,
    )

    completed = Column(
        Boolean,
        default=False,
    nullable=False,
    )

    description = Column(
        String,
        nullable=True,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="goals",
    )

    category = relationship(
        "Category",
        back_populates="goals",
    )

    goal_transactions = relationship(
        "GoalTransaction",
        back_populates="goal",
        cascade="all, delete-orphan",
    )
