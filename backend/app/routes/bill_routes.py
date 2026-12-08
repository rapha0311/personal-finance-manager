from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.bill_schema import BillCreate
from app.services.bill_service import (
    create_new_bill,
    list_bills,
    remove_bill,
    pay_bill,
)
from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter(
    prefix="/bills",
    tags=["Bills"],
)


@router.post("/")
def create(
    data: BillCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_new_bill(
        db,
        data,
        current_user.id,
    )


@router.get("/")
def get_all(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_bills(
        db,
        current_user.id,
    )


@router.delete("/{bill_id}")
def delete(
    bill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return remove_bill(
        db,
        bill_id,
        current_user.id,
    )


@router.put("/{bill_id}/pay")
def pay(
    bill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return pay_bill(
        db,
        bill_id,
        current_user.id,
    )
