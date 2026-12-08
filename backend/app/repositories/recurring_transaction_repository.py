from sqlalchemy.orm import Session

from app.models.recurring_transaction import RecurringTransaction


def create_recurring_transaction(
    db: Session,
    data,
    user_id: int,
):
    recurring = RecurringTransaction(
        **data.model_dump(),
        user_id=user_id,
    )

    db.add(recurring)
    db.commit()
    db.refresh(recurring)

    return recurring


def get_recurring_transactions(
    db: Session,
    user_id: int,
):
    return (
        db.query(RecurringTransaction)
        .filter(RecurringTransaction.user_id == user_id)
        .all()
    )


def get_recurring_transaction_by_id(
    db: Session,
    recurring_id: int,
    user_id: int,
):
    return (
        db.query(RecurringTransaction)
        .filter(
            RecurringTransaction.id == recurring_id,
            RecurringTransaction.user_id == user_id,
        )
        .first()
    )


def update_recurring_transaction(
    db: Session,
    recurring,
):
    db.flush()
    return recurring


def delete_recurring_transaction(
    db: Session,
    recurring,
):
    db.delete(recurring)
    db.commit()


def get_active_recurring_transactions(
    db: Session,
    user_id: int,
):
    return (
        db.query(RecurringTransaction)
        .filter(
            RecurringTransaction.active.is_(True),
            RecurringTransaction.user_id == user_id,
        )
        .all()
    )
