from pydantic import BaseModel


class MonthlyReportResponse(BaseModel):

    month: str

    income: float

    expense: float

    balance: float


class MonthlyComparisonResponse(BaseModel):
    income_change: float
    expense_change: float
    balance_change: float
