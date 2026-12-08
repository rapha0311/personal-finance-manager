from datetime import date

from pydantic import BaseModel


class CategoryTotalResponse(BaseModel):
    category: str
    total: float


class TopExpenseResponse(BaseModel):
    id: int
    title: str
    amount: float
    transaction_date: date
    category: str


class ExecutiveSummaryResponse(BaseModel):
    income: float
    expenses: float
    balance: float
    biggest_category: dict | None
