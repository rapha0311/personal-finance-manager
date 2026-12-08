from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.schemas.goal_schema import GoalCreate, GoalUpdate

from app.services.goal_service import (
    create_new_goal,
    list_goals,
    get_goals_progress,
    remove_goal,
    edit_goal,
)

from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/goals")
def create_goal_route(
    goal: GoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_new_goal(
        db,
        goal,
        current_user.id,
    )


@router.get("/goals")
def get_goals_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_goals(
        db,
        current_user.id,
    )


@router.get("/goals/progress")
def get_goals_progress_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_goals_progress(
        db,
        current_user.id,
    )


@router.put("/goals/{goal_id}")
def update_goal_route(
    goal_id: int,
    goal: GoalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return edit_goal(
        db,
        goal_id,
        goal,
        current_user.id,
    )


@router.delete("/goals/{goal_id}")
def delete_goal_route(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return remove_goal(
        db,
        goal_id,
        current_user.id,
    )
