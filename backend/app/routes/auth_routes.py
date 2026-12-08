from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.core.jwt import create_access_token
from app.core.rate_limiter import limiter
from app.database.connection import get_db
from app.schemas.auth import LoginRequest
from app.services.auth_service import authenticate_user
from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", status_code=status.HTTP_200_OK)
@limiter.limit("5/minute")
def login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db),
):
    user = authenticate_user(db, login_data)

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
    }
