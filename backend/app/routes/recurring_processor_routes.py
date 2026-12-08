from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.auth import get_current_user
from app.models.user import User
from app.services.recurring_processor_service import (
    process_recurring_transactions,
)

router = APIRouter(
    prefix="/recurring-processor",
    tags=["Recurring Processor"],
)


@router.post("/run")
def run_processor(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    process_recurring_transactions(db, current_user.id)

    return {"message": "Processamento concluído"}
