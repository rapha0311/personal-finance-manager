from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.auth import get_current_user
from app.models.user import User
from app.schemas.recurring_transaction_schema import RecurringTransactionCreate
from app.services.recurring_transaction_service import (
    create_recurring,
    remove_recurring,
    list_recurring,
)

router = APIRouter(
    prefix="/recurring-transactions",
    tags=["Recurring Transactions"],
)


@router.post("/")
def create(
    data: RecurringTransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_recurring(
        db,
        data,
        current_user.id,
    )


@router.delete("/{recurring_id}")
def delete(
    recurring_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return remove_recurring(
        db,
        recurring_id,
        current_user.id,
    )


@router.get("/")
def list_all(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_recurring(
        db,
        current_user.id,
    )
