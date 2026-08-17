from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.app.database.session import get_db
from backend.app.schemas.schemas import DailyReportResponse
from backend.app.models.models import DailyReport
from backend.app.services.reports import generate_daily_report

router = APIRouter()

@router.get("/reports/daily", response_model=DailyReportResponse)
def get_latest_daily_report(db: Session = Depends(get_db)):
    report = db.query(DailyReport).order_by(DailyReport.created_at.desc()).first()
    if not report:
        report = generate_daily_report(db)
    return report

@router.post("/reports/daily/generate", response_model=DailyReportResponse)
def create_daily_report(db: Session = Depends(get_db)):
    return generate_daily_report(db)
