from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base, get_db
from app.core.auth import get_current_user
from app.main import app

from app.models.user import User
from app.models.category import Category
from app.models.goal import Goal
from app.models.goal_transaction import GoalTransaction
from app.models.transaction import Transaction
from app.models.bill import Bill
from app.models.recurring_transaction import RecurringTransaction
from app.services.recurring_processor_service import process_recurring_transactions


@pytest.fixture
def financial_context():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    user_a = User(
        name="Usuario A",
        email="integridade-a@example.com",
        password_hash="hash-teste-a",
    )

    user_b = User(
        name="Usuario B",
        email="integridade-b@example.com",
        password_hash="hash-teste-b",
    )

    db.add_all([user_a, user_b])
    db.flush()

    category_income = Category(
        name="Receitas A",
        type="income",
        user_id=user_a.id,
    )

    category_expense = Category(
        name="Despesas A",
        type="expense",
        user_id=user_a.id,
    )

    category_b = Category(
        name="Categoria B",
        type="expense",
        user_id=user_b.id,
    )

    db.add_all([
        category_income,
        category_expense,
        category_b,
    ])
    db.flush()

    goal_a = Goal(
        title="Meta A",
        target_amount=1000.0,
        target_date=date(2027, 12, 31),
        category_id=category_income.id,
        user_id=user_a.id,
    )

    goal_a2 = Goal(
        title="Meta A2",
        target_amount=2000.0,
        target_date=date(2027, 12, 31),
        category_id=category_income.id,
        user_id=user_a.id,
    )

    goal_b = Goal(
        title="Meta B",
        target_amount=3000.0,
        target_date=date(2027, 12, 31),
        category_id=category_b.id,
        user_id=user_b.id,
    )

    db.add_all([goal_a, goal_a2, goal_b])
    db.commit()

    ids = {
        "user_a": user_a.id,
        "user_b": user_b.id,
        "category_income": category_income.id,
        "category_expense": category_expense.id,
        "category_b": category_b.id,
        "goal_a": goal_a.id,
        "goal_a2": goal_a2.id,
        "goal_b": goal_b.id,
    }

    db.close()

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    def override_current_user():
        session = TestingSessionLocal()
        try:
            yield session.get(User, ids["user_a"])
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user

    try:
        with TestClient(app) as client:
            yield client, TestingSessionLocal, ids
    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_current_user, None)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def transaction_payload(ids, allocations=None):
    return {
        "title": "Receita de teste",
        "amount": 500.0,
        "transaction_date": "2026-11-27",
        "transaction_type": "income",
        "category_id": ids["category_income"],
        "goal_allocations": allocations or [],
    }


def test_cria_transacao_sem_alocacao(financial_context):
    client, TestingSessionLocal, ids = financial_context

    response = client.post(
        "/transactions",
        json=transaction_payload(ids),
    )

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )

        assert transaction.title == "Receita de teste"
        assert transaction.amount == 500.0
        assert transaction.transaction_type == "income"
        assert transaction.category_id == ids["category_income"]

        allocations = (
            db.query(GoalTransaction)
            .filter(
                GoalTransaction.transaction_id == transaction.id
            )
            .all()
        )

        assert allocations == []


def test_cria_transacao_com_alocacao_em_meta(financial_context):
    client, TestingSessionLocal, ids = financial_context

    payload = transaction_payload(
        ids,
        [
            {
                "goal_id": ids["goal_a"],
                "amount": 150.0,
            }
        ],
    )

    response = client.post("/transactions", json=payload)

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )

        allocation = (
            db.query(GoalTransaction)
            .filter(
                GoalTransaction.transaction_id == transaction.id
            )
            .one()
        )

        assert allocation.goal_id == ids["goal_a"]
        assert allocation.amount_used == 150.0


def test_edicao_substitui_alocacoes_da_transacao(financial_context):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/transactions",
        json=transaction_payload(
            ids,
            [
                {
                    "goal_id": ids["goal_a"],
                    "amount": 100.0,
                }
            ],
        ),
    )

    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )
        transaction_id = transaction.id

    updated_payload = {
        "title": "Receita atualizada",
        "amount": 600.0,
        "transaction_date": "2026-11-27",
        "transaction_type": "income",
        "category_id": ids["category_income"],
        "goal_allocations": [
            {
                "goal_id": ids["goal_a2"],
                "amount": 250.0,
            }
        ],
    }

    response = client.put(
        f"/transactions/{transaction_id}",
        json=updated_payload,
    )

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = db.get(Transaction, transaction_id)

        assert transaction is not None
        assert transaction.title == "Receita atualizada"
        assert transaction.amount == 600.0

        allocations = (
            db.query(GoalTransaction)
            .filter(
                GoalTransaction.transaction_id == transaction_id
            )
            .all()
        )

        assert len(allocations) == 1
        assert allocations[0].goal_id == ids["goal_a2"]
        assert allocations[0].amount_used == 250.0


def test_exclusao_remove_transacao_e_alocacoes(financial_context):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/transactions",
        json=transaction_payload(
            ids,
            [
                {
                    "goal_id": ids["goal_a"],
                    "amount": 100.0,
                }
            ],
        ),
    )

    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )
        transaction_id = transaction.id

        assert (
            db.query(GoalTransaction)
            .filter(
                GoalTransaction.transaction_id == transaction_id
            )
            .count()
            == 1
        )

    response = client.delete(
        f"/transactions/{transaction_id}"
    )

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        assert db.get(Transaction, transaction_id) is None

        remaining_allocations = (
            db.query(GoalTransaction)
            .filter(
                GoalTransaction.transaction_id == transaction_id
            )
            .count()
        )

        assert remaining_allocations == 0


def test_cria_conta_com_categoria_propria(financial_context):
    client, TestingSessionLocal, ids = financial_context

    response = client.post(
        "/bills/",
        json={
            "title": "Conta de energia",
            "amount": 180.0,
            "due_date": "2027-12-10",
            "category_id": ids["category_expense"],
        },
    )

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        bill = (
            db.query(Bill)
            .filter(Bill.user_id == ids["user_a"])
            .one()
        )

        assert bill.title == "Conta de energia"
        assert bill.amount == 180.0
        assert bill.category_id == ids["category_expense"]
        assert bill.paid is False


def test_criacao_conta_rejeita_categoria_de_outro_usuario(
    financial_context,
):
    client, TestingSessionLocal, ids = financial_context

    response = client.post(
        "/bills/",
        json={
            "title": "Conta com categoria alheia",
            "amount": 180.0,
            "due_date": "2027-12-10",
            "category_id": ids["category_b"],
        },
    )

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        bill = (
            db.query(Bill)
            .filter(
                Bill.title == "Conta com categoria alheia"
            )
            .first()
        )

        assert bill is None


def test_pagamento_gera_exatamente_uma_transacao(financial_context):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/bills/",
        json={
            "title": "Conta de internet",
            "amount": 120.0,
            "due_date": "2027-12-10",
            "category_id": ids["category_expense"],
        },
    )

    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        bill = (
            db.query(Bill)
            .filter(Bill.user_id == ids["user_a"])
            .one()
        )
        bill_id = bill.id

    response = client.put(f"/bills/{bill_id}/pay")

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        bill = db.get(Bill, bill_id)

        assert bill is not None
        assert bill.paid is True
        assert bill.paid_date == date.today()

        transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == ids["user_a"],
                Transaction.title == "Conta de internet",
            )
            .all()
        )

        assert len(transactions) == 1

        transaction = transactions[0]

        assert transaction.amount == 120.0
        assert transaction.transaction_type == "expense"
        assert transaction.category_id == ids["category_expense"]


def test_pagamento_duplicado_nao_gera_segunda_transacao(
    financial_context,
):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/bills/",
        json={
            "title": "Conta de agua",
            "amount": 80.0,
            "due_date": "2027-12-10",
            "category_id": ids["category_expense"],
        },
    )

    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        bill = (
            db.query(Bill)
            .filter(Bill.user_id == ids["user_a"])
            .one()
        )
        bill_id = bill.id

    first_response = client.put(f"/bills/{bill_id}/pay")

    assert first_response.status_code == 200

    second_response = client.put(f"/bills/{bill_id}/pay")

    assert second_response.status_code == 400

    with TestingSessionLocal() as db:
        transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == ids["user_a"],
                Transaction.title == "Conta de agua",
            )
            .all()
        )

        assert len(transactions) == 1


def test_falha_no_pagamento_reverte_conta_e_transacao(
    financial_context,
    monkeypatch,
):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/bills/",
        json={
            "title": "Conta para teste de rollback",
            "amount": 90.0,
            "due_date": "2027-12-10",
            "category_id": ids["category_expense"],
        },
    )

    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        bill = (
            db.query(Bill)
            .filter(Bill.user_id == ids["user_a"])
            .one()
        )
        bill_id = bill.id

    def simulate_transaction_failure(*args, **kwargs):
        raise RuntimeError("Falha simulada na criacao da transacao")

    monkeypatch.setattr(
        "app.services.bill_service.create_transaction",
        simulate_transaction_failure,
    )

    with pytest.raises(RuntimeError):
        client.put(f"/bills/{bill_id}/pay")

    with TestingSessionLocal() as db:
        bill = db.get(Bill, bill_id)

        assert bill is not None
        assert bill.paid is False
        assert bill.paid_date is None

        transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == ids["user_a"],
                Transaction.title == "Conta para teste de rollback",
            )
            .all()
        )

        assert transactions == []


def test_edicao_remove_todas_as_alocacoes_anteriores(financial_context):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/transactions",
        json=transaction_payload(
            ids,
            [
                {
                    "goal_id": ids["goal_a"],
                    "amount": 100.0,
                }
            ],
        ),
    )

    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )
        transaction_id = transaction.id

    updated_payload = {
        "title": "Receita sem destinacao",
        "amount": 500.0,
        "transaction_date": "2026-11-27",
        "transaction_type": "income",
        "category_id": ids["category_income"],
        "goal_allocations": [],
    }

    response = client.put(
        f"/transactions/{transaction_id}",
        json=updated_payload,
    )

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = db.get(Transaction, transaction_id)

        assert transaction is not None
        assert transaction.title == "Receita sem destinacao"

        allocations = (
            db.query(GoalTransaction)
            .filter(
                GoalTransaction.transaction_id == transaction_id
            )
            .all()
        )

        assert allocations == []


def test_falha_ao_criar_vinculo_reverte_transacao(
    financial_context,
    monkeypatch,
):
    client, TestingSessionLocal, ids = financial_context

    def simulate_link_failure(*args, **kwargs):
        raise RuntimeError("Falha simulada ao vincular meta")

    monkeypatch.setattr(
        "app.services.transaction_service.link_transaction_to_goal",
        simulate_link_failure,
    )

    payload = transaction_payload(
        ids,
        [
            {
                "goal_id": ids["goal_a"],
                "amount": 100.0,
            }
        ],
    )

    with pytest.raises(RuntimeError):
        client.post("/transactions", json=payload)

    with TestingSessionLocal() as db:
        transactions = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .all()
        )

        assert transactions == []

        allocations = db.query(GoalTransaction).all()

        assert allocations == []


def test_recorrencia_respeita_data_inicial(financial_context):
    client, TestingSessionLocal, ids = financial_context
    today = date.today()
    start_date = today + timedelta(days=3)

    with TestingSessionLocal() as db:
        recurring = RecurringTransaction(
            title="Recorrencia com inicio futuro",
            amount=50.0,
            transaction_type="expense",
            user_id=ids["user_a"],
            category_id=ids["category_expense"],
            start_date=start_date,
            next_execution=today - timedelta(days=2),
            frequency="daily",
            active=True,
        )
        db.add(recurring)
        db.commit()

        process_recurring_transactions(db, ids["user_a"])

        db.refresh(recurring)

        assert recurring.next_execution == start_date
        assert recurring.last_generated is None
        assert recurring.active is True

        transactions = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .all()
        )
        assert transactions == []


def test_processamento_recorrente_nao_gera_duplicidade(
    financial_context,
):
    client, TestingSessionLocal, ids = financial_context
    today = date.today()

    with TestingSessionLocal() as db:
        recurring = RecurringTransaction(
            title="Recorrencia diaria",
            amount=75.0,
            transaction_type="expense",
            user_id=ids["user_a"],
            category_id=ids["category_expense"],
            start_date=today,
            next_execution=today,
            frequency="daily",
            active=True,
        )
        db.add(recurring)
        db.commit()

        process_recurring_transactions(db, ids["user_a"])
        process_recurring_transactions(db, ids["user_a"])

        transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == ids["user_a"],
                Transaction.title == "Recorrencia diaria",
            )
            .all()
        )

        db.refresh(recurring)

        assert len(transactions) == 1
        assert transactions[0].transaction_date == today
        assert recurring.last_generated == today
        assert recurring.next_execution == today + timedelta(days=1)


def test_falha_no_processamento_reverte_todas_as_recorrencias(
    financial_context,
    monkeypatch,
):
    client, TestingSessionLocal, ids = financial_context
    today = date.today()

    with TestingSessionLocal() as db:
        first = RecurringTransaction(
            title="Recorrencia valida",
            amount=100.0,
            transaction_type="expense",
            user_id=ids["user_a"],
            category_id=ids["category_expense"],
            start_date=today,
            next_execution=today,
            frequency="daily",
            active=True,
        )

        second = RecurringTransaction(
            title="Recorrencia com frequencia invalida",
            amount=200.0,
            transaction_type="expense",
            user_id=ids["user_a"],
            category_id=ids["category_expense"],
            start_date=today,
            next_execution=today,
            frequency="invalid",
            active=True,
        )

        db.add_all([first, second])
        db.commit()

        first_id = first.id
        second_id = second.id

        monkeypatch.setattr(
            "app.services.recurring_processor_service.get_active_recurring_transactions",
            lambda session, user_id: [first, second],
        )

        with pytest.raises(ValueError, match="Frequ"):
            process_recurring_transactions(db, ids["user_a"])

        transactions = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .all()
        )

        assert transactions == []

        db.expire_all()

        first_after = db.get(RecurringTransaction, first_id)
        second_after = db.get(RecurringTransaction, second_id)

        assert first_after.next_execution == today
        assert first_after.last_generated is None
        assert second_after.next_execution == today
        assert second_after.last_generated is None


def test_vinculo_direto_em_meta_valida_valor_e_receita(financial_context):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/transactions",
        json=transaction_payload(ids),
    )
    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )
        transaction_id = transaction.id

    response = client.post(
        "/goal-transactions",
        json={
            "goal_id": ids["goal_a"],
            "transaction_id": transaction_id,
            "amount_used": 150.0,
        },
    )

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        allocation = (
            db.query(GoalTransaction)
            .filter(GoalTransaction.transaction_id == transaction_id)
            .one()
        )
        assert allocation.goal_id == ids["goal_a"]
        assert allocation.amount_used == 150.0


def test_vinculo_direto_rejeita_valor_zero(financial_context):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/transactions",
        json=transaction_payload(ids),
    )
    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )
        transaction_id = transaction.id

    response = client.post(
        "/goal-transactions",
        json={
            "goal_id": ids["goal_a"],
            "transaction_id": transaction_id,
            "amount_used": 0,
        },
    )

    assert response.status_code == 400

    with TestingSessionLocal() as db:
        assert db.query(GoalTransaction).count() == 0


def test_vinculo_direto_rejeita_despesa(financial_context):
    client, TestingSessionLocal, ids = financial_context

    payload = transaction_payload(ids)
    payload["title"] = "Despesa para teste de vínculo"
    payload["transaction_type"] = "expense"
    payload["category_id"] = ids["category_expense"]

    create_response = client.post("/transactions", json=payload)
    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )
        transaction_id = transaction.id

    response = client.post(
        "/goal-transactions",
        json={
            "goal_id": ids["goal_a"],
            "transaction_id": transaction_id,
            "amount_used": 50.0,
        },
    )

    assert response.status_code == 400

    with TestingSessionLocal() as db:
        assert db.query(GoalTransaction).count() == 0


def test_vinculo_direto_rejeita_total_maior_que_receita(financial_context):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/transactions",
        json=transaction_payload(
            ids,
            [{"goal_id": ids["goal_a"], "amount": 400.0}],
        ),
    )
    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )
        transaction_id = transaction.id

    response = client.post(
        "/goal-transactions",
        json={
            "goal_id": ids["goal_a2"],
            "transaction_id": transaction_id,
            "amount_used": 150.0,
        },
    )

    assert response.status_code == 400

    with TestingSessionLocal() as db:
        allocations = (
            db.query(GoalTransaction)
            .filter(GoalTransaction.transaction_id == transaction_id)
            .all()
        )
        assert len(allocations) == 1
        assert allocations[0].amount_used == 400.0


def test_vinculo_direto_rejeita_meta_concluida(financial_context):
    client, TestingSessionLocal, ids = financial_context

    create_response = client.post(
        "/transactions",
        json=transaction_payload(ids),
    )
    assert create_response.status_code == 200

    with TestingSessionLocal() as db:
        transaction = (
            db.query(Transaction)
            .filter(Transaction.user_id == ids["user_a"])
            .one()
        )
        transaction_id = transaction.id

        goal = db.get(Goal, ids["goal_a"])
        goal.completed = True
        db.commit()

    response = client.post(
        "/goal-transactions",
        json={
            "goal_id": ids["goal_a"],
            "transaction_id": transaction_id,
            "amount_used": 100.0,
        },
    )

    assert response.status_code == 400

    with TestingSessionLocal() as db:
        assert db.query(GoalTransaction).count() == 0
