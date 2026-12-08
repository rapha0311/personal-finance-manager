from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.category_schema import CategoryCreate, CategoryUpdate
from app.services.category_service import (
    create_new_category,
    list_categories,
    remove_category,
    get_category,
    edit_category,
)
from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/categories")
def create_category_route(
    category: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_new_category(db, category, current_user.id)


@router.get("/categories")
def get_categories_route(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    return list_categories(db, current_user.id)


@router.delete("/categories/{category_id}")
def delete_category_route(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return remove_category(db, category_id, current_user.id)


@router.get("/categories/{category_id}")
def get_category_route(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_category(db, category_id, current_user.id)


@router.put("/categories/{category_id}")
def update_category_route(
    category_id: int,
    category: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return edit_category(db, category_id, category.name, category.type, current_user.id)
