from sqlalchemy import func, extract, case
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.category import Category


def create_transaction(
    db: Session,
    transaction: Transaction,
    commit: bool = True,
):
    db.add(transaction)
    db.flush()

    if commit:
        db.commit()
        db.refresh(transaction)

    return transaction


def get_transactions(
    db: Session,
    user_id: int,
    page: int = 1,
    page_size: int = 20,
    transaction_type: str = None,
    category_id: int = None,
    start_date=None,
    end_date=None,
    search: str = None,
):
    query = db.query(Transaction).filter(Transaction.user_id == user_id)

    if transaction_type:
        query = query.filter(Transaction.transaction_type == transaction_type)

    if category_id:
        query = query.filter(Transaction.category_id == category_id)

    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)

    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)

    if search:
        query = query.filter(Transaction.title.ilike(f"%{search}%"))

    return (
        query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )


def get_transaction_by_id(
    db: Session,
    transaction_id: int,
    user_id: int,
):
    return (
        db.query(Transaction)
        .filter(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id,
        )
        .first()
    )


def delete_transaction(
    db: Session,
    transaction: Transaction,
    commit: bool = True,
):
    db.delete(transaction)
    db.flush()

    if commit:
        db.commit()


def update_transaction(
    db: Session,
    transaction: Transaction,
    title: str,
    amount: float,
    transaction_date,
    transaction_type,
    category_id: int,
    commit: bool = True,
):
    transaction.title = title
    transaction.amount = amount
    transaction.transaction_date = transaction_date
    transaction.transaction_type = transaction_type
    transaction.category_id = category_id

    db.flush()

    if commit:
        db.commit()
        db.refresh(transaction)

    return transaction


# ============================================================
# DASHBOARD / RELATÓRIOS
# ============================================================


def get_total_income(
    db: Session,
    start_date=None,
    end_date=None,
    user_id: int = None,
):
    query = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.transaction_type == "income"
    )

    if user_id is not None:
        query = query.filter(Transaction.user_id == user_id)

    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)

    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)

    return query.scalar()


def get_total_expenses(
    db: Session,
    start_date=None,
    end_date=None,
    user_id: int = None,
):
    query = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.transaction_type == "expense"
    )

    if user_id is not None:
        query = query.filter(Transaction.user_id == user_id)

    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)

    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)

    return query.scalar()


def get_expenses_by_category(
    db: Session,
    start_date=None,
    end_date=None,
    user_id: int = None,
):
    query = (
        db.query(
            Category.name,
            func.sum(Transaction.amount),
        )
        .join(
            Transaction,
            Transaction.category_id == Category.id,
        )
        .filter(Transaction.transaction_type == "expense")
    )

    if user_id is not None:
        query = query.filter(Transaction.user_id == user_id)

    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)

    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)

    return (
        query.group_by(Category.name)
        .order_by(func.sum(Transaction.amount).desc())
        .all()
    )


def get_monthly_report(
    db: Session,
    user_id: int = None,
):
    query = db.query(
        extract("year", Transaction.transaction_date).label("year"),
        extract("month", Transaction.transaction_date).label("month"),
        func.sum(
            case(
                (
                    Transaction.transaction_type == "income",
                    Transaction.amount,
                ),
                else_=0,
            )
        ).label("income"),
        func.sum(
            case(
                (
                    Transaction.transaction_type == "expense",
                    Transaction.amount,
                ),
                else_=0,
            )
        ).label("expense"),
    )

    if user_id is not None:
        query = query.filter(Transaction.user_id == user_id)

    return (
        query.group_by(
            extract("year", Transaction.transaction_date),
            extract("month", Transaction.transaction_date),
        )
        .order_by(
            extract("year", Transaction.transaction_date),
            extract("month", Transaction.transaction_date),
        )
        .all()
    )


def get_top_expenses(
    db: Session,
    start_date=None,
    end_date=None,
    limit=5,
    user_id: int = None,
):
    query = db.query(Transaction).filter(Transaction.transaction_type == "expense")

    if user_id is not None:
        query = query.filter(Transaction.user_id == user_id)

    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)

    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)

    return query.order_by(Transaction.amount.desc()).limit(limit).all()


def get_average_daily_expense(
    db: Session,
    start_date=None,
    end_date=None,
    user_id: int = None,
):
    query = db.query(
        func.sum(Transaction.amount).label("total"),
        func.count(func.distinct(Transaction.transaction_date)).label("days"),
    ).filter(Transaction.transaction_type == "expense")

    if user_id is not None:
        query = query.filter(Transaction.user_id == user_id)

    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)

    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)

    result = query.first()

    if not result or not result.days:
        return 0

    return float(result.total or 0) / result.days


def get_total_transactions(
    db: Session,
    user_id: int = None,
):
    query = db.query(func.count(Transaction.id))

    if user_id is not None:
        query = query.filter(Transaction.user_id == user_id)

    return query.scalar()


def get_latest_transactions(
    db: Session,
    limit: int = 5,
    user_id: int = None,
):
    query = db.query(Transaction)

    if user_id is not None:
        query = query.filter(Transaction.user_id == user_id)

    return (
        query.order_by(
            Transaction.transaction_date.desc(),
            Transaction.id.desc(),
        )
        .limit(limit)
        .all()
    )


def get_previous_month_summary(
    db: Session,
    user_id: int = None,
):
    from datetime import date

    today = date.today()

    if today.month == 1:
        year = today.year - 1
        month = 12
    else:
        year = today.year
        month = today.month - 1

    query = db.query(
        func.coalesce(
            func.sum(
                case(
                    (
                        Transaction.transaction_type == "income",
                        Transaction.amount,
                    ),
                    else_=0,
                )
            ),
            0,
        ).label("income"),
        func.coalesce(
            func.sum(
                case(
                    (
                        Transaction.transaction_type == "expense",
                        Transaction.amount,
                    ),
                    else_=0,
                )
            ),
            0,
        ).label("expense"),
    ).filter(
        extract("year", Transaction.transaction_date) == year,
        extract("month", Transaction.transaction_date) == month,
    )

    if user_id is not None:
        query = query.filter(Transaction.user_id == user_id)

    result = query.first()

    income = float(result.income or 0)
    expense = float(result.expense or 0)

    return {
        "income": income,
        "expense": expense,
        "balance": income - expense,
    }
