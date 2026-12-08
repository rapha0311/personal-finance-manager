from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from app.repositories.category_repository import (
    create_category,
    get_categories,
    get_category_by_id,
    delete_category,
    update_category,
)
from app.schemas.category_schema import CategoryCreate
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.goal import Goal


def create_new_category(db: Session, data: CategoryCreate, user_id: int):
    category = Category(
        name=data.name,
        type=data.type,
        user_id=user_id,
    )
    return create_category(db, category)


def list_categories(db: Session, user_id: int):
    return get_categories(db, user_id)


def remove_category(db: Session, category_id: int, user_id: int):
    category = get_category_by_id(db, category_id, user_id)

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada",
        )

    has_transactions = (
        db.query(Transaction.id)
        .filter(
            Transaction.category_id == category_id,
            Transaction.user_id == user_id,
        )
        .first()
        is not None
    )

    if has_transactions:
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir esta categoria porque existem transações vinculadas.",
        )

    has_goals = (
        db.query(Goal.id)
        .filter(
            Goal.category_id == category_id,
            Goal.user_id == user_id,
        )
        .first()
        is not None
    )

    if has_goals:
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir esta categoria porque existem metas vinculadas.",
        )

    try:
        delete_category(db, category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir esta categoria porque existem registros vinculados.",
        )

    return {"message": "Categoria removida"}


def get_category(db: Session, category_id: int, user_id: int):
    category = get_category_by_id(db, category_id, user_id)

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada",
        )

    return category


def edit_category(
    db: Session,
    category_id: int,
    name: str,
    type: str,
    user_id: int,
):
    category = get_category_by_id(db, category_id, user_id)

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada",
        )

    return update_category(db, category, name, type)
