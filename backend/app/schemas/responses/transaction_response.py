from datetime import date

from pydantic import BaseModel


class LatestTransactionResponse(BaseModel):

    id: int
    title: str
    amount: float
    transaction_type: str
    transaction_date: date
    category: str


class TransactionSummaryResponse(BaseModel):
    income: float
    expenses: float
    current_balance: float


class CategoryExpenseResponse(BaseModel):
    category: str
    total: float
