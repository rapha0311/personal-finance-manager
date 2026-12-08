from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import SECRET_KEY, ALGORITHM
from app.core.jwt import create_access_token
from app.database.connection import Base, get_db
from app.main import app
from app.models.user import User


@pytest.fixture
def auth_context():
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

    user = User(
        name="Usuário de teste",
        email="auth_teste@example.com",
        password_hash="senha_ficticia",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    client = TestClient(app)

    yield {
        "client": client,
        "db": db,
        "user": user,
    }

    client.close()
    app.dependency_overrides.clear()
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_auth_me_sem_token_rejeita_acesso(auth_context):
    response = auth_context["client"].get("/auth/me")

    assert response.status_code in (401, 403)


def test_auth_me_com_token_malformado_rejeita_acesso(auth_context):
    response = auth_context["client"].get(
        "/auth/me",
        headers={"Authorization": "Bearer token-invalido"},
    )

    assert response.status_code == 401


def test_auth_me_com_token_expirado_rejeita_acesso(auth_context):
    expired_payload = {
        "sub": str(auth_context["user"].id),
        "exp": datetime.now(timezone.utc) - timedelta(minutes=5),
    }

    expired_token = jwt.encode(
        expired_payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    response = auth_context["client"].get(
        "/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401


def test_auth_me_com_usuario_inexistente_rejeita_acesso(auth_context):
    token = create_access_token(999999999)

    response = auth_context["client"].get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_auth_me_com_token_valido_retorna_usuario(auth_context):
    user = auth_context["user"]
    token = create_access_token(user.id)

    response = auth_context["client"].get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": user.id,
        "name": user.name,
        "email": user.email,
    }


@pytest.mark.parametrize(
    "path",
    [
        "/categories/",
        "/transactions/",
        "/goals/",
        "/bills/",
    ],
)
def test_rotas_protegidas_rejeitam_acesso_sem_token(
    auth_context,
    path,
):
    response = auth_context["client"].get(path)

    assert response.status_code in (401, 403)

def test_auth_me_com_token_sem_exp_rejeita_acesso(auth_context):
    payload = {
        "sub": str(auth_context["user"].id),
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    response = auth_context["client"].get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "subject",
    [
        123,
        "nao-numerico",
        [],
        None,
    ],
)
def test_auth_me_com_sub_invalido_rejeita_acesso(auth_context, subject):
    payload = {
        "sub": subject,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    response = auth_context["client"].get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
