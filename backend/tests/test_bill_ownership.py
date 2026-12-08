from datetime import date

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
from app.models.bill import Bill
from app.models.transaction import Transaction


@pytest.fixture
def test_context():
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
        name="Usuário A",
        email="usuario_a_teste@example.com",
        password_hash="senha_teste",
    )

    user_b = User(
        name="Usuário B",
        email="usuario_b_teste@example.com",
        password_hash="senha_teste",
    )

    db.add_all([user_a, user_b])
    db.commit()
    db.refresh(user_a)
    db.refresh(user_b)

    category_a = Category(
        name="Categoria A",
        type="expense",
        user_id=user_a.id,
    )

    category_b = Category(
        name="Categoria B",
        type="expense",
        user_id=user_b.id,
    )

    db.add_all([category_a, category_b])
    db.commit()
    db.refresh(category_b)

    bill_b = Bill(
        title="Conta do usuário B",
        amount=150.00,
        due_date=date(2026, 12, 10),
        paid=False,
        paid_date=None,
        category_id=category_b.id,
        user_id=user_b.id,
    )

    db.add(bill_b)
    db.commit()
    db.refresh(bill_b)

    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_current_user] = lambda: user_a

    client = TestClient(app)

    yield {
        "client": client,
        "db": db,
        "user_a": user_a,
        "user_b": user_b,
        "bill_b": bill_b,
    }

    client.close()
    app.dependency_overrides.clear()
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_listagem_nao_retorna_contas_de_outro_usuario(test_context):
    client = test_context["client"]
    bill_b = test_context["bill_b"]

    response = client.get("/bills/")

    assert response.status_code == 200

    bills = response.json()

    assert all(
        bill["id"] != bill_b.id
        for bill in bills
    )


def test_usuario_nao_exclui_conta_de_outro_usuario(test_context):
    client = test_context["client"]
    db = test_context["db"]
    user_b = test_context["user_b"]
    bill_b = test_context["bill_b"]
    bill_b_id = bill_b.id

    response = client.delete(f"/bills/{bill_b_id}")

    assert response.status_code == 404

    db.refresh(bill_b)

    assert bill_b.user_id == user_b.id
    assert bill_b.paid is False


def test_usuario_nao_paga_conta_de_outro_usuario(test_context):
    client = test_context["client"]
    db = test_context["db"]
    user_a = test_context["user_a"]
    bill_b = test_context["bill_b"]

    response = client.put(f"/bills/{bill_b.id}/pay")

    assert response.status_code == 404

    db.refresh(bill_b)

    assert bill_b.user_id == test_context["user_b"].id
    assert bill_b.paid is False
    assert bill_b.paid_date is None

    transactions = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_a.id)
        .all()
    )

    assert transactions == []