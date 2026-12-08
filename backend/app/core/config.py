import os

from app.core.environment import load_environment

load_environment()

APP_ENV = os.getenv("APP_ENV", "development").strip().lower()

SECRET_KEY = os.getenv("SECRET_KEY")

CHAVE_DESENVOLVIMENTO = "chave-secreta-temporaria-desenvolvimento"

if APP_ENV in ("production", "prod"):
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY precisa estar configurada em produção.")

    if SECRET_KEY == CHAVE_DESENVOLVIMENTO:
        raise RuntimeError("A chave secreta temporária não pode ser usada em produção.")

    if len(SECRET_KEY) < 32:
        raise RuntimeError("SECRET_KEY deve possuir pelo menos 32 caracteres.")

else:
    SECRET_KEY = SECRET_KEY or CHAVE_DESENVOLVIMENTO


ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
