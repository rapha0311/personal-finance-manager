from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.auth import get_current_user
from app.models.user import User
from app.services.analytics_service import (
    get_top_categories,
    get_executive_summary,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


@router.get("/executive-summary")
def executive_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    print(
        f"ANALYTICS SUMMARY: " f"user_id={current_user.id}, email={current_user.email}"
    )
    return get_executive_summary(db, current_user.id)


@router.get("/top-categories")
def top_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    print(
        f"ANALYTICS TOP CATEGORIES: "
        f"user_id={current_user.id}, email={current_user.email}"
    )
    return get_top_categories(db, current_user.id)
