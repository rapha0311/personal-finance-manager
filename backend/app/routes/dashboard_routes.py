from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.auth import get_current_user
from app.models.user import User

from app.services.dashboard_service import (
    get_net_worth,
    get_forecast,
    get_dashboard_summary,
    get_category_expenses,
)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/categories")
def categories(
    start_date: date = None,
    end_date: date = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_category_expenses(
        db,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/net-worth")
def net_worth(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_net_worth(
        db,
        current_user.id,
    )


@router.get("/forecast")
def forecast(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_forecast(
        db,
        current_user.id,
    )


@router.get("/summary")
def summary(
    start_date: date = None,
    end_date: date = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_dashboard_summary(
        db,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
    )
