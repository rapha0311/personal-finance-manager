from datetime import date

from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.schemas.transaction_schema import TransactionCreate, TransactionUpdate

from app.core.auth import get_current_user
from app.models.user import User

from app.services.dashboard_service import (
    get_dashboard_summary,
    get_dashboard_insights,
)

from app.schemas.responses.dashboard_response import (
    DashboardSummaryResponse,
    DashboardKPIsResponse,
    FinancialAlertResponse,
)

from app.schemas.responses.report_response import (
    MonthlyReportResponse,
    MonthlyComparisonResponse,
)

from app.schemas.responses.analytics_response import (
    ExecutiveSummaryResponse,
    CategoryTotalResponse,
    TopExpenseResponse,
)

from app.schemas.responses.transaction_response import (
    LatestTransactionResponse,
    TransactionSummaryResponse,
)

from app.services.transaction_service import (
    create_new_transaction,
    list_transactions,
    get_transaction,
    remove_transaction,
    get_summary,
    edit_transaction,
    get_monthly_financial_report,
    get_monthly_comparison,
    get_executive_summary,
    get_top_categories,
    get_top_expenses_service,
    get_dashboard_kpis,
    get_latest_transactions_service,
)

from app.services.goal_service import get_financial_alerts

router = APIRouter()


@router.post("/transactions")
def create_transaction_route(
    transaction: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_new_transaction(
        db=db,
        title=transaction.title,
        amount=transaction.amount,
        transaction_date=transaction.transaction_date,
        transaction_type=transaction.transaction_type,
        category_id=transaction.category_id,
        goal_allocations=transaction.goal_allocations,
        user_id=current_user.id,
    )


@router.get("/transactions")
def get_transactions_route(
    page: int = 1,
    page_size: int = 10,
    transaction_type: str = None,
    category_id: int = None,
    start_date: date = None,
    end_date: date = None,
    search: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_transactions(
        db,
        current_user.id,
        page,
        page_size,
        transaction_type,
        category_id,
        start_date,
        end_date,
        search,
    )


@router.get(
    "/transactions/summary",
    response_model=TransactionSummaryResponse,
)
def summary_route(
    start_date: date = None,
    end_date: date = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_summary(
        db,
        current_user.id,
        start_date,
        end_date,
    )


@router.get("/transactions/{transaction_id}")
def get_transaction_route(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_transaction(
        db,
        transaction_id,
        current_user.id,
    )


@router.delete("/transactions/{transaction_id}")
def delete_transaction_route(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return remove_transaction(
        db,
        transaction_id,
        current_user.id,
    )


@router.put("/transactions/{transaction_id}")
def update_transaction_route(
    transaction_id: int,
    transaction: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return edit_transaction(
        db=db,
        transaction_id=transaction_id,
        title=transaction.title,
        amount=transaction.amount,
        transaction_date=transaction.transaction_date,
        transaction_type=transaction.transaction_type,
        category_id=transaction.category_id,
        goal_allocations=transaction.goal_allocations,
        user_id=current_user.id,
    )


@router.get(
    "/reports/monthly",
    response_model=list[MonthlyReportResponse],
)
def monthly_report_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_monthly_financial_report(
        db,
        current_user.id,
    )


@router.get(
    "/dashboard/comparison",
    response_model=MonthlyComparisonResponse,
)
def comparison_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_monthly_comparison(
        db,
        current_user.id,
    )


@router.get(
    "/dashboard/alerts",
    response_model=list[FinancialAlertResponse],
)
def alerts_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_financial_alerts(db, current_user.id)


@router.get(
    "/analytics/top-expenses",
    response_model=list[TopExpenseResponse],
)
def top_expenses_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_top_expenses_service(db, current_user.id)


@router.get(
    "/dashboard/kpis",
    response_model=DashboardKPIsResponse,
)
def dashboard_kpis_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return get_dashboard_kpis(db, current_user.id)


@router.get("/dashboard/latest-transactions")
def latest_transactions_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_latest_transactions_service(db, current_user.id)


@router.get("/dashboard/insights")
def dashboard_insights_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return get_dashboard_insights(db, current_user.id)
