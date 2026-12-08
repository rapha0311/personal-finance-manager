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
from app.models.goal import Goal


@pytest.fixture
def category_test_context():
    # Banco isolado em memoria; nao usa os registros do banco real.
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
        name="Usuario A",
        email="categoria-a-teste@example.com",
        password_hash="hash-teste-a",
    )
    user_b = User(
        name="Usuario B",
        email="categoria-b-teste@example.com",
        password_hash="hash-teste-b",
    )

    db.add_all([user_a, user_b])
    db.flush()

    category_a = Category(
        name="Categoria A",
        type="expense",
        user_id=user_a.id,
    )
    category_b = Category(
        name="Categoria B original",
        type="expense",
        user_id=user_b.id,
    )

    db.add_all([category_a, category_b])
    db.commit()

    ids = {
        "user_a": user_a.id,
        "user_b": user_b.id,
        "category_a": category_a.id,
        "category_b": category_b.id,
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
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


def test_usuario_nao_consulta_categoria_de_outro_usuario(
    category_test_context,
):
    client, TestingSessionLocal, ids = category_test_context

    response = client.get(f"/categories/{ids['category_b']}")

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        category = db.get(Category, ids["category_b"])
        assert category is not None
        assert category.name == "Categoria B original"
        assert category.user_id == ids["user_b"]


def test_usuario_nao_altera_categoria_de_outro_usuario(
    category_test_context,
):
    client, TestingSessionLocal, ids = category_test_context

    response = client.put(
        f"/categories/{ids['category_b']}",
        json={"name": "Nome alterado indevidamente", "type": "income"},
    )

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        category = db.get(Category, ids["category_b"])
        assert category is not None
        assert category.name == "Categoria B original"
        assert category.type == "expense"
        assert category.user_id == ids["user_b"]


def test_usuario_nao_exclui_categoria_de_outro_usuario(
    category_test_context,
):
    client, TestingSessionLocal, ids = category_test_context

    response = client.delete(f"/categories/{ids['category_b']}")

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        category = db.get(Category, ids["category_b"])
        assert category is not None
        assert category.name == "Categoria B original"
        assert category.user_id == ids["user_b"]


def test_listagem_retorna_apenas_categorias_do_usuario(
    category_test_context,
):
    client, _, ids = category_test_context

    response = client.get("/categories")

    assert response.status_code == 200

    categories = response.json()
    category_ids = {category["id"] for category in categories}

    assert ids["category_a"] in category_ids
    assert ids["category_b"] not in category_ids


def test_usuario_exclui_categoria_sem_vinculos(
    category_test_context,
):
    client, TestingSessionLocal, ids = category_test_context

    response = client.delete(f"/categories/{ids['category_a']}")

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        category = db.get(Category, ids["category_a"])
        assert category is None


def test_usuario_nao_exclui_categoria_com_transacoes(
    category_test_context,
):
    client, TestingSessionLocal, ids = category_test_context

    with TestingSessionLocal() as db:
        transaction = Transaction(
            title="Transacao de teste",
            amount=150.00,
            transaction_date=date.today(),
            transaction_type="expense",
            user_id=ids["user_a"],
            category_id=ids["category_a"],
        )
        db.add(transaction)
        db.commit()

    response = client.delete(f"/categories/{ids['category_a']}")

    assert response.status_code == 409

    with TestingSessionLocal() as db:
        category = db.get(Category, ids["category_a"])
        assert category is not None

        transaction = (
            db.query(Transaction)
            .filter(
                Transaction.category_id == ids["category_a"],
                Transaction.user_id == ids["user_a"],
            )
            .first()
        )
        assert transaction is not None


def test_usuario_nao_exclui_categoria_com_metas(
    category_test_context,
):
    client, TestingSessionLocal, ids = category_test_context

    with TestingSessionLocal() as db:
        goal = Goal(
            title="Meta de teste",
            target_amount=1000.00,
            target_date=date.today(),
            completed=False,
            description="Meta vinculada a categoria",
            user_id=ids["user_a"],
            category_id=ids["category_a"],
        )
        db.add(goal)
        db.commit()

    response = client.delete(f"/categories/{ids['category_a']}")

    assert response.status_code == 409

    with TestingSessionLocal() as db:
        category = db.get(Category, ids["category_a"])
        assert category is not None

        goal = (
            db.query(Goal)
            .filter(
                Goal.category_id == ids["category_a"],
                Goal.user_id == ids["user_a"],
            )
            .first()
        )
        assert goal is not None
