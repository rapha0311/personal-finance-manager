from datetime import date

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.bill import Bill
from app.models.transaction import Transaction

from app.repositories.bill_repository import (
    create_bill,
    get_bills,
    get_bill_by_id,
    update_bill,
    delete_bill,
)

from app.repositories.transaction_repository import create_transaction
from app.repositories.category_repository import get_category_by_id


def create_new_bill(db: Session, data, user_id: int):
    if data.amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="O valor da conta deve ser maior que zero.",
        )

    category = get_category_by_id(
        db,
        data.category_id,
        user_id,
    )

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada.",
        )

    bill = Bill(**data.model_dump())

    return create_bill(
        db,
        bill,
        user_id,
    )


def list_bills(db: Session, user_id: int):
    return get_bills(
        db,
        user_id,
    )


def remove_bill(db: Session, bill_id: int, user_id: int):
    bill = get_bill_by_id(
        db,
        bill_id,
        user_id,
    )

    if not bill:
        raise HTTPException(
            status_code=404,
            detail="Conta não encontrada.",
        )

    if bill.paid:
        raise HTTPException(
            status_code=400,
            detail="Não é possível remover uma conta que já foi paga.",
        )

    delete_bill(
        db,
        bill,
    )

    return {"message": "Conta removida com sucesso."}


def pay_bill(db: Session, bill_id: int, user_id: int):
    bill = get_bill_by_id(
        db,
        bill_id,
        user_id,
    )

    if not bill:
        raise HTTPException(
            status_code=404,
            detail="Conta não encontrada.",
        )

    if bill.paid:
        raise HTTPException(
            status_code=400,
            detail="Esta conta já foi paga.",
        )

    try:
        today = date.today()

        bill.paid = True
        bill.paid_date = today

        transaction = Transaction(
            title=bill.title,
            amount=bill.amount,
            transaction_date=today,
            transaction_type="expense",
            category_id=bill.category_id,
            user_id=user_id,
        )

        create_transaction(
            db,
            transaction,
            commit=False,
        )

        db.commit()
        db.refresh(bill)

        return {
            "message": "Conta paga com sucesso.",
            "bill": bill,
        }

    except Exception:
        db.rollback()
        raise
