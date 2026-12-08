from datetime import date

from pydantic import BaseModel, Field

from app.schemas.enums import TransactionType


class GoalAllocation(BaseModel):
    goal_id: int
    amount: float


class TransactionCreate(BaseModel):
    title: str
    amount: float
    transaction_date: date
    category_id: int
    transaction_type: TransactionType
    goal_allocations: list[GoalAllocation] = Field(default_factory=list)


class TransactionUpdate(BaseModel):
    title: str
    amount: float
    transaction_date: date
    transaction_type: TransactionType
    category_id: int
    goal_allocations: list[GoalAllocation] = Field(default_factory=list)
