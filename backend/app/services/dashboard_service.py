from datetime import date

from app.repositories.recurring_transaction_repository import (
    get_active_recurring_transactions,
)

from app.services.recurring_processor_service import (
    get_next_execution_date,
)

from app.repositories.bill_repository import (
    get_pending_bills,
    get_pending_amount,
)

from app.repositories.goal_repository import (
    get_active_goals,
)

from app.services.goal_service import get_goals_progress

from app.repositories.transaction_repository import (
    get_monthly_report,
    get_total_income,
    get_total_expenses,
    get_expenses_by_category,
)


def get_net_worth(
    db,
    user_id: int,
):
    monthly = get_monthly_report(
        db,
        user_id=user_id,
    )

    result = []
    accumulated = 0

    for item in monthly:
        income = float(item.income or 0)
        expense = float(item.expense or 0)

        balance = income - expense
        accumulated += balance

        result.append(
            {
                "month": f"{int(item.year)}-{int(item.month):02}",
                "balance": accumulated,
            }
        )

    return result


def get_current_balance(
    db,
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

    return float(income or 0) - float(expenses or 0)


def get_forecast(
    db,
    user_id: int,
):
    # Nesta etapa o repository de recorrentes ainda não foi
    # adaptado para user_id. Por isso mantemos a chamada atual.
    recurring = get_active_recurring_transactions(
        db,
        user_id,
    )

    forecast = []
    current_date = date.today()

    for month_offset in range(6):
        forecast_month = current_date.month + month_offset
        forecast_year = current_date.year

        while forecast_month > 12:
            forecast_month -= 12
            forecast_year += 1

        month_start = date(
            forecast_year,
            forecast_month,
            1,
        )

        if forecast_month == 12:
            next_month_start = date(
                forecast_year + 1,
                1,
                1,
            )
        else:
            next_month_start = date(
                forecast_year,
                forecast_month + 1,
                1,
            )

        month_income = 0
        month_expense = 0

        for item in recurring:
            if not item.active:
                continue

            if not item.next_execution:
                continue

            execution_date = item.next_execution

            while execution_date < next_month_start:

                if execution_date < month_start:
                    execution_date = get_next_execution_date(
                        execution_date,
                        item.frequency,
                    )
                    continue

                if item.start_date is not None and execution_date < item.start_date:
                    execution_date = get_next_execution_date(
                        execution_date,
                        item.frequency,
                    )
                    continue

                if item.end_date is not None and execution_date > item.end_date:
                    break

                value = float(item.amount or 0)

                if item.transaction_type == "income":
                    month_income += value
                else:
                    month_expense += value

                execution_date = get_next_execution_date(
                    execution_date,
                    item.frequency,
                )

        forecast.append(
            {
                "month": f"{forecast_year}-{forecast_month:02}",
                "income": month_income,
                "expense": month_expense,
                "balance": month_income - month_expense,
            }
        )

    return forecast


def get_dashboard_summary(
    db,
    user_id: int,
    start_date=None,
    end_date=None,
):
    income = float(
        get_total_income(
            db,
            start_date,
            end_date,
            user_id=user_id,
        )
        or 0
    )

    expenses = float(
        get_total_expenses(
            db,
            start_date,
            end_date,
            user_id=user_id,
        )
        or 0
    )

    forecast = get_forecast(
        db,
        user_id,
    )

    next_month_balance = 0

    if len(forecast) > 1:
        next_month_balance = forecast[1]["balance"]

    return {
        "current_balance": income - expenses,
        "monthly_income": income,
        "monthly_expenses": expenses,
        "pending_bills": get_pending_bills(db, user_id),
        "pending_amount": get_pending_amount(db, user_id),
        "active_goals": get_active_goals(db, user_id),
        "forecast_next_month": next_month_balance,
    }


def get_category_expenses(
    db,
    user_id: int,
    start_date=None,
    end_date=None,
):
    data = get_expenses_by_category(
        db,
        start_date,
        end_date,
        user_id=user_id,
    )

    return [
        {
            "category": category,
            "total": float(total or 0),
        }
        for category, total in data
    ]


def get_dashboard_insights(
    db,
    user_id: int,
):
    insights = []

    summary = get_dashboard_summary(
        db,
        user_id=user_id,
    )

    if summary["monthly_expenses"] > summary["monthly_income"]:
        insights.append(
            {
                "type": "danger",
                "icon": "🚨",
                "title": "Despesas maiores que receitas",
                "message": (
                    "Neste período suas despesas ultrapassaram " "suas receitas."
                ),
            }
        )

    elif summary["monthly_income"] > 0:
        savings = summary["monthly_income"] - summary["monthly_expenses"]

        percentage = (savings / summary["monthly_income"]) * 100

        if percentage >= 20:
            insights.append(
                {
                    "type": "success",
                    "icon": "🎉",
                    "title": "Excelente economia",
                    "message": (f"Você economizou {percentage:.0f}% " "da sua renda."),
                }
            )

        elif percentage >= 10:
            insights.append(
                {
                    "type": "info",
                    "icon": "💡",
                    "title": "Boa economia",
                    "message": (f"Você economizou {percentage:.0f}% " "da sua renda."),
                }
            )

    # A camada de metas ainda será adaptada para user_id.
    goals = get_goals_progress(db, user_id)

    for goal in goals:
        if goal["completed"]:
            insights.append(
                {
                    "type": "success",
                    "icon": "🏆",
                    "title": "Meta concluída",
                    "message": (f'A meta "{goal["title"]}" foi concluída.'),
                }
            )

        elif goal["progress"] >= 75:
            insights.append(
                {
                    "type": "info",
                    "icon": "🎯",
                    "title": "Meta avançando",
                    "message": (
                        f'A meta "{goal["title"]}" já atingiu '
                        f'{goal["progress"]:.0f}%.'
                    ),
                }
            )

    return insights
