import math

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.goal_transaction import GoalTransaction
from app.repositories.goal_transaction_repository import (
    create_goal_transaction,
    get_goal_transactions_by_goal,
    get_goal_transactions_by_transaction,
    delete_goal_transaction,
)
from app.repositories.goal_repository import get_goal_by_id
from app.repositories.transaction_repository import get_transaction_by_id


def link_transaction_to_goal(
    db: Session,
    goal_id: int,
    transaction_id: int,
    amount_used: float,
    user_id: int,
    commit=True,
):
    if not math.isfinite(amount_used) or amount_used <= 0:
        raise HTTPException(
            status_code=400,
            detail="O valor destinado a uma meta deve ser maior que zero",
        )

    goal = get_goal_by_id(db, goal_id, user_id)

    if not goal:
        raise HTTPException(
            status_code=404,
            detail="Meta não encontrada.",
        )

    if goal.completed:
        raise HTTPException(
            status_code=400,
            detail="Não é possível destinar valores a uma meta concluída.",
        )

    transaction = get_transaction_by_id(db, transaction_id, user_id)

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transação não encontrada.",
        )

    if transaction.transaction_type != "income":
        raise HTTPException(
            status_code=400,
            detail="Somente receitas podem ser destinadas a metas.",
        )

    # Aplica exclusões pendentes antes de recalcular as alocações.
    # Isso é necessário durante a edição de uma receita.
    db.flush()

    existing_links = get_goal_transactions_by_transaction(
        db,
        transaction_id,
    )

    total_already_allocated = sum(
        float(link.amount_used or 0)
        for link in existing_links
    )

    if total_already_allocated + amount_used > float(transaction.amount):
        raise HTTPException(
            status_code=400,
            detail="A soma das alocações não pode ser maior que o valor da receita.",
        )

    goal_transaction = GoalTransaction(
        goal_id=goal_id,
        transaction_id=transaction_id,
        amount_used=amount_used,
    )

    return create_goal_transaction(
        db,
        goal_transaction,
        commit=commit,
    )

def unlink_transaction_from_goals(
    db: Session,
    transaction_id: int,
    commit=True,
):
    links = get_goal_transactions_by_transaction(
        db,
        transaction_id,
    )

    for link in links:
        delete_goal_transaction(
            db,
            link,
            commit=commit,
        )


def get_goal_progress(
    db: Session,
    goal_id: int,
):
    goal_transactions = get_goal_transactions_by_goal(
        db,
        goal_id,
    )

    total = sum(float(item.amount_used or 0) for item in goal_transactions)

    return total
