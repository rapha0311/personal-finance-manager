from datetime import date

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.goal import Goal

from app.services.goal_transaction_service import get_goal_progress

from app.repositories.goal_repository import (
    create_goal,
    get_goals,
    get_goal_by_id,
    update_goal,
    delete_goal,
)

from app.repositories.goal_transaction_repository import (
    get_goal_transactions_by_goal,
)

from app.repositories.category_repository import get_category_by_id


def create_new_goal(
    db: Session,
    data,
    user_id: int,
):
    category = get_category_by_id(
        db,
        data.category_id,
        user_id,
    )

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada",
        )

    goal = Goal(
        title=data.title,
        target_amount=data.target_amount,
        target_date=data.target_date,
        category_id=data.category_id,
        user_id=user_id,
    )

    return create_goal(
        db,
        goal,
    )


def list_goals(
    db: Session,
    user_id: int,
):
    return get_goals(
        db,
        user_id,
    )


def get_goals_progress(
    db: Session,
    user_id: int,
):
    goals = get_goals(
        db,
        user_id,
    )

    today = date.today()
    result = []

    for goal in goals:
        target = float(goal.target_amount or 0)

        current = get_goal_progress(
            db,
            goal.id,
        )

        progress = 0

        if target > 0:
            progress = round(
                (current / target) * 100,
                1,
            )

        completed = target > 0 and current >= target

        progress = min(
            progress,
            100,
        )

        remaining = max(
            target - current,
            0,
        )

        monthly_needed = 0
        estimated_finish = None

        if goal.target_date:
            months_remaining = (goal.target_date.year - today.year) * 12 + (
                goal.target_date.month - today.month
            )

            months_remaining = max(
                months_remaining,
                1,
            )

            monthly_needed = round(
                remaining / months_remaining,
                2,
            )

            estimated_finish = goal.target_date.strftime("%m/%Y")

        result.append(
            {
                "id": goal.id,
                "title": goal.title,
                "target_amount": target,
                "current_amount": current,
                "progress": progress,
                "remaining": remaining,
                "monthly_needed": monthly_needed,
                "estimated_finish": estimated_finish,
                "completed": completed,
            }
        )

    return result


def remove_goal(
    db: Session,
    goal_id: int,
    user_id: int,
):
    goal = get_goal_by_id(
        db,
        goal_id,
        user_id,
    )

    if not goal:
        raise HTTPException(
            status_code=404,
            detail="Meta não encontrada",
        )

    goal_transactions = get_goal_transactions_by_goal(
        db,
        goal_id,
    )

    if goal_transactions:
        raise HTTPException(
            status_code=400,
            detail="Não é possível remover uma meta que possui transações vinculadas",
        )

    delete_goal(
        db,
        goal,
    )

    return {"message": "Meta removida"}


def edit_goal(
    db: Session,
    goal_id: int,
    data,
    user_id: int,
):
    goal = get_goal_by_id(
        db,
        goal_id,
        user_id,
    )

    if not goal:
        raise HTTPException(
            status_code=404,
            detail="Meta não encontrada",
        )

    category = get_category_by_id(
        db,
        data.category_id,
        user_id,
    )

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada",
        )

    goal.title = data.title
    goal.target_amount = data.target_amount
    goal.target_date = data.target_date
    goal.category_id = data.category_id

    return update_goal(
        db,
        goal,
    )


def get_financial_alerts(
    db: Session,
    user_id: int,
):
    goals = get_goals_progress(
        db,
        user_id,
    )

    alerts = []

    for goal in goals:
        progress = goal["progress"]

        if goal["completed"]:
            alerts.append(
                {
                    "type": "success",
                    "icon": "🏆",
                    "title": "Meta concluída",
                    "message": (f'A meta "{goal["title"]}" ' "foi concluída."),
                }
            )

        elif progress >= 90:
            alerts.append(
                {
                    "type": "success",
                    "icon": "🎯",
                    "title": "Meta quase concluída",
                    "message": (
                        f'A meta "{goal["title"]}" '
                        f"já atingiu {progress:.0f}% "
                        "do objetivo."
                    ),
                }
            )

        elif progress >= 60:
            alerts.append(
                {
                    "type": "info",
                    "icon": "📈",
                    "title": "Bom progresso",
                    "message": (
                        f'A meta "{goal["title"]}" '
                        f"está com {progress:.0f}% "
                        "concluída."
                    ),
                }
            )

        elif progress < 20:
            alerts.append(
                {
                    "type": "warning",
                    "icon": "⚠️",
                    "title": "Meta parada",
                    "message": (
                        f'A meta "{goal["title"]}" '
                        f"ainda possui apenas "
                        f"{progress:.0f}% de progresso."
                    ),
                }
            )

    return alerts
