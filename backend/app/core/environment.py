from pathlib import Path

from dotenv import load_dotenv


BACKEND_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_ROOT / ".env"


def load_environment() -> None:
    """
    Carrega as vari?veis de backend/.env, se o arquivo existir.

    Vari?veis j? definidas no ambiente do sistema t?m prioridade.
    """
    load_dotenv(dotenv_path=ENV_FILE, override=False)
