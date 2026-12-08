
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import verify_password
from app.database.connection import Base, get_db
from app.main import app
from app.models.user import User


def create_test_context():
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

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    client = TestClient(app)

    return engine, db, client


def test_cadastro_armazena_senha_com_hash():
    engine, db, client = create_test_context()

    try:
        response = client.post(
            "/users",
            json={
                "name": "Usuario Teste",
                "email": "novo@example.com",
                "password": "SenhaSegura123",
            },
        )

        assert response.status_code == 201

        user = db.query(User).filter(
            User.email == "novo@example.com"
        ).first()

        assert user is not None
        assert user.password_hash != "SenhaSegura123"
        assert verify_password("SenhaSegura123", user.password_hash)

    finally:
        client.close()
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_resposta_cadastro_nao_expoe_senha():
    engine, db, client = create_test_context()

    try:
        response = client.post(
            "/users",
            json={
                "name": "Usuario Teste",
                "email": "resposta@example.com",
                "password": "SenhaSegura123",
            },
        )

        assert response.status_code == 201
        assert "password" not in response.json()
        assert "password_hash" not in response.json()

    finally:
        client.close()
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_cadastro_rejeita_email_duplicado():
    engine, db, client = create_test_context()

    try:
        payload = {
            "name": "Usuario Teste",
            "email": "duplicado@example.com",
            "password": "SenhaSegura123",
        }

        primeira = client.post("/users", json=payload)
        segunda = client.post("/users", json=payload)

        assert primeira.status_code == 201
        assert segunda.status_code == 409

    finally:
        client.close()
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_login_com_senha_correta():
    engine, db, client = create_test_context()

    try:
        cadastro = client.post(
            "/users",
            json={
                "name": "Usuario Teste",
                "email": "login@example.com",
                "password": "SenhaSegura123",
            },
        )

        assert cadastro.status_code == 201

        response = client.post(
            "/auth/login",
            json={
                "email": "login@example.com",
                "password": "SenhaSegura123",
            },
        )

        assert response.status_code == 200
        assert "access_token" in response.json()
        assert response.json()["token_type"] == "bearer"

    finally:
        client.close()
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_login_com_senha_incorreta():
    engine, db, client = create_test_context()

    try:
        client.post(
            "/users",
            json={
                "name": "Usuario Teste",
                "email": "senha@example.com",
                "password": "SenhaSegura123",
            },
        )

        response = client.post(
            "/auth/login",
            json={
                "email": "senha@example.com",
                "password": "SenhaErrada123",
            },
        )

        assert response.status_code == 401

    finally:
        client.close()
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_login_com_email_inexistente_rejeita_acesso():
    engine, db, client = create_test_context()

    try:
        response = client.post(
            "/auth/login",
            json={
                "email": "inexistente@example.com",
                "password": "SenhaSegura123",
            },
        )

        assert response.status_code == 401

    finally:
        client.close()
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()

def test_login_com_usuario_sem_senha_rejeita_acesso():
    engine, db, client = create_test_context()

    try:
        user = User(
            name="Usuario sem senha",
            email="sem_senha@example.com",
            password_hash=None,
        )

        db.add(user)
        db.commit()

        response = client.post(
            "/auth/login",
            json={
                "email": "sem_senha@example.com",
                "password": "SenhaSegura123",
            },
        )

        assert response.status_code == 401

    finally:
        client.close()
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_login_usa_mensagem_generica_para_usuario_sem_senha():
    engine, db, client = create_test_context()

    try:
        user = User(
            name="Usuario sem senha",
            email="sem_senha@example.com",
            password_hash=None,
        )

        db.add(user)
        db.commit()

        response = client.post(
            "/auth/login",
            json={
                "email": "sem_senha@example.com",
                "password": "SenhaSegura123",
            },
        )

        assert response.json()["detail"] == "E-mail ou senha inválidos."

    finally:
        client.close()
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
