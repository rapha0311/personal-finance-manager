from datetime import date

from dateutil.relativedelta import relativedelta

from fastapi import HTTPException

from app.repositories.category_repository import get_category_by_id

from app.models.transaction import Transaction
from app.repositories.recurring_transaction_repository import (
    get_active_recurring_transactions,
    update_recurring_transaction,
)


def get_next_execution_date(current_date, frequency):
    if frequency == "daily":
        return current_date + relativedelta(days=1)
    if frequency == "weekly":
        return current_date + relativedelta(weeks=1)
    if frequency == "monthly":
        return current_date + relativedelta(months=1)
    if frequency == "yearly":
        return current_date + relativedelta(years=1)

    raise ValueError(f"Frequência inválida: {frequency}")


def process_recurring_transactions(db, user_id: int):
    today = date.today()

    recurring_list = get_active_recurring_transactions(
        db,
        user_id,
    )
    for recurring in recurring_list:
        category = get_category_by_id(
            db,
            recurring.category_id,
            user_id,
        )

        if category is None:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"A recorrência {recurring.id} possui uma categoria "
                    "inexistente ou que não pertence a este usuário. "
                    "Corrija a recorrência antes de processá-la."
                ),
            )

    try:
        for recurring in recurring_list:
            if (
                recurring.start_date is not None
                and recurring.next_execution < recurring.start_date
            ):
                recurring.next_execution = recurring.start_date

            if (
                recurring.end_date is not None
                and recurring.next_execution > recurring.end_date
            ):
                recurring.active = False
                update_recurring_transaction(db, recurring)
                continue

            while recurring.next_execution <= today:
                if (
                    recurring.end_date is not None
                    and recurring.next_execution > recurring.end_date
                ):
                    recurring.active = False
                    break

                transaction = Transaction(
                    title=recurring.title,
                    amount=recurring.amount,
                    transaction_type=recurring.transaction_type,
                    category_id=recurring.category_id,
                    transaction_date=recurring.next_execution,
                    user_id=user_id,
                )

                db.add(transaction)

                recurring.last_generated = recurring.next_execution
                recurring.next_execution = get_next_execution_date(
                    recurring.next_execution,
                    recurring.frequency,
                )

            if (
                recurring.end_date is not None
                and recurring.next_execution > recurring.end_date
            ):
                recurring.active = False

            update_recurring_transaction(db, recurring)

        db.commit()

    except Exception:
        db.rollback()
        raise
