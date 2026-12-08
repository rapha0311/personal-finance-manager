from sqlalchemy import Column, Integer, String
from app.models.goal_transaction import GoalTransaction
from sqlalchemy.orm import relationship
from app.database.connection import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True, index=True)
    password_hash = Column(String, nullable=True)

    categories = relationship(
        "Category", back_populates="user", cascade="all, delete-orphan"
    )

    transactions = relationship(
        "Transaction", back_populates="user", cascade="all, delete-orphan"
    )

    goals = relationship("Goal", back_populates="user", cascade="all, delete-orphan")

    recurring_transactions = relationship(
        "RecurringTransaction", back_populates="user", cascade="all, delete-orphan"
    )

    bills = relationship("Bill", back_populates="user", cascade="all, delete-orphan")
