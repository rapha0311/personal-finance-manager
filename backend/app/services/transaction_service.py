from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.repositories.transaction_repository import (
    create_transaction,
    get_transactions,
    get_transaction_by_id,
    delete_transaction,
    get_total_income,
    get_total_expenses,
    update_transaction,
    get_expenses_by_category,
    get_monthly_report,
    get_top_expenses,
    get_average_daily_expense,
    get_total_transactions,
    get_latest_transactions,
    get_previous_month_summary,
)

from app.repositories.bill_repository import (
    get_pending_bills,
    get_pending_amount,
)

from app.repositories.goal_repository import (
    get_active_goals,
    get_goal_by_id,
)

from app.models.transaction import Transaction

from app.services.dashboard_service import get_forecast

from app.repositories.category_repository import get_category_by_id
from app.services.goal_transaction_service import (
    link_transaction_to_goal,
    unlink_transaction_from_goals,
)


def create_new_transaction(
    db: Session,
    title: str,
    amount: float,
    transaction_date,
    transaction_type: str,
    category_id: int,
    goal_allocations=None,
    *,
    user_id: int,
):
    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="O valor da transação deve ser maior que zero",
        )

    category = get_category_by_id(db, category_id, user_id)

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada",
        )

    goal_allocations = goal_allocations or []

    if transaction_type != "income" and goal_allocations:
        raise HTTPException(
            status_code=400,
            detail="Somente receitas podem ser destinadas a metas",
        )

    total_allocated = 0

    for allocation in goal_allocations:

        if allocation.amount <= 0:
            raise HTTPException(
                status_code=400,
                detail="O valor destinado a uma meta deve ser maior que zero",
            )

        goal = get_goal_by_id(db, allocation.goal_id, user_id)

        if not goal:
            raise HTTPException(
                status_code=404,
                detail=f"Meta {allocation.goal_id} não encontrada",
            )

        if goal.completed:
            raise HTTPException(
                status_code=400,
                detail=f'A meta "{goal.title}" já está concluída',
            )

        total_allocated += allocation.amount

    if total_allocated > amount:
        raise HTTPException(
            status_code=400,
            detail="A soma das alocações não pode ser maior que o valor da receita",
        )

    try:
        transaction = Transaction(
            title=title,
            amount=amount,
            transaction_date=transaction_date,
            transaction_type=transaction_type,
            category_id=category_id,
            user_id=user_id,
        )

        transaction = create_transaction(
            db,
            transaction,
            commit=False,
        )

        """ transaction = create_transaction(
            db,
            title,
            amount,
            transaction_date,
            transaction_type,
            category_id,
            commit=False,
        ) """

        for allocation in goal_allocations:

            link_transaction_to_goal(
                db=db,
                goal_id=allocation.goal_id,
                transaction_id=transaction.id,
                amount_used=allocation.amount,
                user_id=user_id,
                commit=False,
            )

        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:
        db.rollback()
        raise


def list_transactions(
    db: Session,
    user_id: int,
    page,
    page_size,
    transaction_type=None,
    category_id=None,
    start_date=None,
    end_date=None,
    search=None,
):

    return get_transactions(
        db,
        user_id,
        page,
        page_size,
        transaction_type,
        category_id,
        start_date,
        end_date,
        search,
    )


def get_transaction(db: Session, transaction_id: int, user_id: int):

    transaction = get_transaction_by_id(db, transaction_id, user_id)

    if not transaction:

        raise HTTPException(status_code=404, detail="Transação não encontrada")

    return transaction


def remove_transaction(db: Session, transaction_id: int, user_id: int):
    transaction = get_transaction_by_id(db, transaction_id, user_id)

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transação não encontrada",
        )

    try:
        unlink_transaction_from_goals(
            db,
            transaction.id,
            commit=False,
        )

        delete_transaction(
            db,
            transaction,
            commit=False,
        )

        db.commit()

        return {"message": "Transação removida"}

    except Exception:
        db.rollback()
        raise


def get_summary(
    db: Session,
    user_id: int,
    start_date=None,
    end_date=None,
):
    income = get_total_income(
        db,
        start_date,
        end_date,
        user_id=user_id,
    )

    expenses = get_total_expenses(
        db,
        start_date,
        end_date,
        user_id=user_id,
    )

    current_balance = float(income) - float(expenses)

    return {
        "income": income,
        "expenses": expenses,
        "current_balance": current_balance,
    }


def edit_transaction(
    db: Session,
    transaction_id: int,
    title: str,
    amount: float,
    transaction_date,
    transaction_type: str,
    category_id: int,
    goal_allocations=None,
    *,
    user_id: int,
):
    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="O valor da transação deve ser maior que zero",
        )

    transaction = get_transaction_by_id(db, transaction_id, user_id)

    if not transaction:
        raise HTTPException(
            status_code=404,
            detail="Transação não encontrada",
        )

    category = get_category_by_id(db, category_id, user_id)

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada",
        )

    goal_allocations = goal_allocations or []

    if transaction_type != "income" and goal_allocations:
        raise HTTPException(
            status_code=400,
            detail="Somente receitas podem ser destinadas a metas",
        )

    total_allocated = 0

    for allocation in goal_allocations:

        if allocation.amount <= 0:
            raise HTTPException(
                status_code=400,
                detail="O valor destinado a uma meta deve ser maior que zero",
            )

        goal = get_goal_by_id(db, allocation.goal_id, user_id)

        if not goal:
            raise HTTPException(
                status_code=404,
                detail=f"Meta {allocation.goal_id} não encontrada",
            )

        if goal.completed:
            raise HTTPException(
                status_code=400,
                detail=f'A meta "{goal.title}" já está concluída',
            )

        total_allocated += allocation.amount

    if total_allocated > amount:
        raise HTTPException(
            status_code=400,
            detail="A soma das alocações não pode ser maior que o valor da receita",
        )

    try:

        unlink_transaction_from_goals(
            db,
            transaction.id,
            commit=False,
        )

        updated_transaction = update_transaction(
            db,
            transaction,
            title,
            amount,
            transaction_date,
            transaction_type,
            category_id,
            commit=False,
        )

        for allocation in goal_allocations:

            link_transaction_to_goal(
                db=db,
                goal_id=allocation.goal_id,
                transaction_id=updated_transaction.id,
                amount_used=allocation.amount,
                user_id=user_id,
                commit=False,
            )

        db.commit()
        db.refresh(updated_transaction)

        return updated_transaction

    except Exception:
        db.rollback()
        raise


def get_category_expenses(
    db: Session,
    user_id: int,
    start_date=None,
    end_date=None,
):
    data = get_expenses_by_category(
        db,
        start_date,
        end_date,
        user_id,
    )

    return [
        {
            "category": item[0],
            "total": float(item[1] or 0),
        }
        for item in data
    ]


def get_monthly_financial_report(
    db: Session,
    user_id: int,
):

    report = get_monthly_report(
        db,
        user_id=user_id,
    )

    result = []

    for row in report:

        income = float(row.income or 0)

        expense = float(row.expense or 0)

        result.append(
            {
                "month": f"{int(row.year)}-{int(row.month):02d}",
                "income": income,
                "expense": expense,
                "balance": income - expense,
            }
        )

    return result


def get_monthly_comparison(
    db: Session,
    user_id: int,
):

    report = get_monthly_financial_report(
        db,
        user_id,
    )

    if len(report) < 2:

        return {"income_change": 0, "expense_change": 0, "balance_change": 0}

    current = report[-1]

    previous = report[-2]

    def calculate_change(current_value, previous_value):

        if previous_value == 0:

            return 100 if current_value > 0 else 0

        # Evita distorções quando o mês anterior é negativo
        if previous_value < 0:

            return round((current_value - previous_value), 2)

        return round(((current_value - previous_value) / previous_value) * 100, 2)

    return {
        "income_change": calculate_change(current["income"], previous["income"]),
        "expense_change": calculate_change(current["expense"], previous["expense"]),
        "balance_change": calculate_change(current["balance"], previous["balance"]),
    }


def get_executive_summary(db: Session, user_id: int):

    summary = get_summary(db, user_id)

    categories = get_category_expenses(db, user_id)

    biggest_category = None

    if categories:

        biggest_category = max(categories, key=lambda x: x["total"])

    return {
        "income": summary["income"],
        "expenses": summary["expenses"],
        "balance": summary["current_balance"],
        "biggest_category": biggest_category,
    }


def get_top_categories(db: Session, user_id: int):

    return sorted(
        get_category_expenses(db, user_id),
        key=lambda x: x["total"],
        reverse=True,
    )[:5]


def get_top_expenses_service(db: Session, user_id: int):

    expenses = get_top_expenses(db, user_id=user_id)

    result = []

    for expense in expenses:

        result.append(
            {
                "id": expense.id,
                "title": expense.title,
                "amount": float(expense.amount),
                "transaction_date": expense.transaction_date,
                "category": expense.category.name,
            }
        )

    return result


def get_dashboard_kpis(db: Session, user_id: int):
    current = get_summary(db, user_id=user_id)
    previous = get_previous_month_summary(db, user_id=user_id)
    categories = get_category_expenses(db, user_id=user_id)

    biggest_category = max(categories, key=lambda x: x["total"]) if categories else None

    average_daily = get_average_daily_expense(
        db,
        user_id=user_id,
    )

    def percent(current_value, previous_value):
        if previous_value == 0:
            return 0

        return round(
            ((current_value - previous_value) / previous_value) * 100,
            2,
        )

    return {
        "current_balance": current["current_balance"],
        "income": current["income"],
        "expenses": current["expenses"],
        "income_variation": percent(
            current["income"],
            previous["income"] if previous else 0,
        ),
        "expense_variation": percent(
            current["expenses"],
            previous["expense"] if previous else 0,
        ),
        "average_daily_expense": average_daily,
        "biggest_category": biggest_category,
        "pending_bills": get_pending_bills(db, user_id),
        "pending_amount": get_pending_amount(db, user_id),
        "active_goals": get_active_goals(db, user_id),
    }


def get_latest_transactions_service(db: Session, user_id: int):

    transactions = get_latest_transactions(
        db,
        user_id=user_id,
    )

    result = []

    for item in transactions:

        result.append(
            {
                "id": item.id,
                "title": item.title,
                "amount": float(item.amount),
                "transaction_type": item.transaction_type,
                "transaction_date": item.transaction_date,
                "category": item.category.name,
            }
        )

    return result
