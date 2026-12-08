from fastapi import HTTPException

from app.repositories.category_repository import get_category_by_id

from app.repositories.recurring_transaction_repository import (
    create_recurring_transaction,
    get_recurring_transactions,
    get_recurring_transaction_by_id,
    delete_recurring_transaction,
)


def create_recurring(db, data, user_id: int):
    category = get_category_by_id(
        db,
        data.category_id,
        user_id,
    )

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada para este usuário.",
        )

    return create_recurring_transaction(
        db,
        data,
        user_id,
    )


def list_recurring(db, user_id: int):
    return get_recurring_transactions(
        db,
        user_id,
    )


def get_all_recurring(db, user_id: int):
    return get_recurring_transactions(
        db,
        user_id,
    )


def remove_recurring(
    db,
    recurring_id: int,
    user_id: int,
):
    recurring = get_recurring_transaction_by_id(
        db,
        recurring_id,
        user_id,
    )

    if recurring:
        delete_recurring_transaction(
            db,
            recurring,
        )

    return recurring
