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
from app.models.transaction import Transaction


@pytest.fixture
def test_context():
    # Banco SQLite em memória, separado do banco real.
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()

    user_a = User(
        name="Usuário A",
        email="usuario-a-teste@example.com",
        password_hash="hash-teste-a",
    )
    user_b = User(
        name="Usuário B",
        email="usuario-b-teste@example.com",
        password_hash="hash-teste-b",
    )

    db.add_all([user_a, user_b])
    db.flush()

    category_b = Category(
        name="Categoria do usuário B",
        type="expense",
        user_id=user_b.id,
    )
    db.add(category_b)
    db.flush()

    transaction_b = Transaction(
        title="Transação original do usuário B",
        amount=150.0,
        transaction_date=date(2026, 1, 15),
        transaction_type="expense",
        category_id=category_b.id,
        user_id=user_b.id,
    )
    db.add(transaction_b)
    db.commit()

    ids = {
        "user_a": user_a.id,
        "user_b": user_b.id,
        "category_b": category_b.id,
        "transaction_b": transaction_b.id,
    }

    db.close()

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    def override_current_user_a():
        session = TestingSessionLocal()
        try:
            user = session.get(User, ids["user_a"])
            yield user
        finally:
            session.close()

    # A dependência de autenticação é substituída por um usuário de teste.
    # Isso testa a autorização das rotas, sem testar a emissão do JWT.
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user_a

    with TestClient(app) as client:
        yield client, TestingSessionLocal, ids

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_usuario_nao_consulta_transacao_de_outro_usuario(test_context):
    client, TestingSessionLocal, ids = test_context

    response = client.get(f"/transactions/{ids['transaction_b']}")

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        transaction = db.get(Transaction, ids["transaction_b"])
        assert transaction is not None
        assert transaction.title == "Transação original do usuário B"
        assert transaction.amount == 150.0
        assert transaction.user_id == ids["user_b"]


def test_usuario_nao_altera_transacao_de_outro_usuario(test_context):
    client, TestingSessionLocal, ids = test_context

    payload = {
        "title": "Tentativa de alteração indevida",
        "amount": 999.0,
        "transaction_date": "2026-01-15",
        "transaction_type": "expense",
        "category_id": ids["category_b"],
        "goal_allocations": [],
    }

    response = client.put(
        f"/transactions/{ids['transaction_b']}",
        json=payload,
    )

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        transaction = db.get(Transaction, ids["transaction_b"])
        assert transaction is not None
        assert transaction.title == "Transação original do usuário B"
        assert transaction.amount == 150.0
        assert transaction.user_id == ids["user_b"]


def test_usuario_nao_exclui_transacao_de_outro_usuario(test_context):
    client, TestingSessionLocal, ids = test_context

    response = client.delete(f"/transactions/{ids['transaction_b']}")

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        transaction = db.get(Transaction, ids["transaction_b"])
        assert transaction is not None
        assert transaction.title == "Transação original do usuário B"
        assert transaction.amount == 150.0
        assert transaction.user_id == ids["user_b"]