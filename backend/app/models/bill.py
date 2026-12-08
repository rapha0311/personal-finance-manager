from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Date,
    Boolean,
    ForeignKey,
)

from sqlalchemy.orm import relationship

from app.database.connection import Base


class Bill(Base):

    __tablename__ = "bills"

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

    due_date = Column(
        Date,
        nullable=False,
    )

    paid = Column(
        Boolean,
        default=False,
    nullable=False,
    )

    paid_date = Column(
        Date,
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
        back_populates="bills",
    )

    category = relationship(
        "Category",
    )
