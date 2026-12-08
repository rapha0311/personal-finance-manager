
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.repositories.user_repository import get_user_by_email
from app.schemas.auth import LoginRequest


def authenticate_user(db: Session, login_data: LoginRequest):
    user = get_user_by_email(db, login_data.email)

    mensagem_erro = "E-mail ou senha inválidos."

    if not user or not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=mensagem_erro,
        )

    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=mensagem_erro,
        )

    return user
