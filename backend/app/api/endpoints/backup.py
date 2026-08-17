from fastapi import APIRouter, Depends, Response
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from backend.app.database.session import get_db
from backend.app.services.seed import export_db_to_excel
import os

router = APIRouter()

@router.get("/backup/excel/export")
def export_excel_backup(db: Session = Depends(get_db)):
    filepath = export_db_to_excel(db)
    if not os.path.exists(filepath):
        return {"error": "Export failed"}
    return FileResponse(
        filepath,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="ai_opportunity_backup.xlsx"
    )
