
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
from app.models.goal import Goal


@pytest.fixture
def goal_test_context():
    # Banco SQLite em memória, separado dos dados financeiros reais.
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
        email="meta-a-teste@example.com",
        password_hash="hash-teste-a",
    )
    user_b = User(
        name="Usuário B",
        email="meta-b-teste@example.com",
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
        name="Categoria B",
        type="expense",
        user_id=user_b.id,
    )

    db.add_all([category_a, category_b])
    db.flush()

    goal_a = Goal(
        title="Meta A",
        target_amount=500.0,
        target_date=date(2027, 12, 31),
        category_id=category_a.id,
        user_id=user_a.id,
    )
    goal_b = Goal(
        title="Meta B original",
        target_amount=1000.0,
        target_date=date(2027, 12, 31),
        category_id=category_b.id,
        user_id=user_b.id,
    )

    db.add_all([goal_a, goal_b])
    db.commit()

    ids = {
        "user_a": user_a.id,
        "user_b": user_b.id,
        "category_a": category_a.id,
        "category_b": category_b.id,
        "goal_a": goal_a.id,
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
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


def test_usuario_nao_altera_meta_de_outro_usuario(goal_test_context):
    client, TestingSessionLocal, ids = goal_test_context

    response = client.put(
        f"/goals/{ids['goal_b']}",
        json={
            "title": "Tentativa de alteração",
            "target_amount": 9999.0,
            "target_date": "2028-12-31",
            "category_id": ids["category_a"],
        },
    )

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        goal = db.get(Goal, ids["goal_b"])
        assert goal is not None
        assert goal.title == "Meta B original"
        assert goal.target_amount == 1000.0
        assert goal.category_id == ids["category_b"]
        assert goal.user_id == ids["user_b"]


def test_usuario_nao_exclui_meta_de_outro_usuario(goal_test_context):
    client, TestingSessionLocal, ids = goal_test_context

    response = client.delete(f"/goals/{ids['goal_b']}")

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        goal = db.get(Goal, ids["goal_b"])
        assert goal is not None
        assert goal.title == "Meta B original"
        assert goal.user_id == ids["user_b"]


def test_listagem_retorna_apenas_metas_do_usuario(goal_test_context):
    client, _, ids = goal_test_context

    response = client.get("/goals")

    assert response.status_code == 200

    goals = response.json()
    goal_ids = {goal["id"] for goal in goals}

    assert ids["goal_a"] in goal_ids
    assert ids["goal_b"] not in goal_ids


def test_progresso_retorna_apenas_metas_do_usuario(goal_test_context):
    client, _, ids = goal_test_context

    response = client.get("/goals/progress")

    assert response.status_code == 200

    goals = response.json()
    goal_ids = {goal["id"] for goal in goals}

    assert ids["goal_a"] in goal_ids
    assert ids["goal_b"] not in goal_ids


def test_criacao_de_meta_rejeita_categoria_de_outro_usuario(
    goal_test_context,
):
    client, TestingSessionLocal, ids = goal_test_context

    response = client.post(
        "/goals",
        json={
            "title": "Meta com categoria alheia",
            "target_amount": 300.0,
            "target_date": "2027-12-31",
            "category_id": ids["category_b"],
        },
    )

    assert response.status_code == 404

    with TestingSessionLocal() as db:
        created_goal = (
            db.query(Goal)
            .filter(Goal.title == "Meta com categoria alheia")
            .first()
        )
        assert created_goal is None
