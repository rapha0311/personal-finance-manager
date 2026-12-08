from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.auth import get_current_user
from app.models.user import User
from app.services.report_service import generate_excel_report

router = APIRouter()


@router.get("/reports/export")
def export_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    file = generate_excel_report(
        db,
        current_user.id,
    )

    return StreamingResponse(
        file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=finance_report.xlsx"},
    )
