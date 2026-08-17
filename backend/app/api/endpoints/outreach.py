from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.app.database.session import get_db
from backend.app.schemas.schemas import OutreachResponse, FollowUpResponse
from backend.app.schemas.approval_schema import OutreachApproveRequest
from backend.app.models.models import Outreach, FollowUp
from backend.app.services.outreach import generate_outreach_for_lead
from backend.app.services.approval import approve_and_send_outreach, reject_outreach_draft, execute_followup

router = APIRouter()

@router.get("/outreach", response_model=List[OutreachResponse])
def list_outreaches(db: Session = Depends(get_db)):
    return db.query(Outreach).all()

@router.post("/leads/{lead_id}/generate-outreach", response_model=OutreachResponse)
def generate_outreach(lead_id: int, db: Session = Depends(get_db)):
    try:
        outreach = generate_outreach_for_lead(db, lead_id)
        return outreach
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/outreach/{outreach_id}/approve", response_model=OutreachResponse)
def approve_outreach(outreach_id: int, req: OutreachApproveRequest = None, db: Session = Depends(get_db)):
    try:
        subj = req.subject if req else None
        body = req.body if req else None
        outreach = approve_and_send_outreach(db, outreach_id, edited_subject=subj, edited_body=body)
        return outreach
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/outreach/{outreach_id}/reject", response_model=OutreachResponse)
def reject_outreach(outreach_id: int, db: Session = Depends(get_db)):
    try:
        outreach = reject_outreach_draft(db, outreach_id)
        return outreach
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/followups", response_model=List[FollowUpResponse])
def list_followups(db: Session = Depends(get_db)):
    return db.query(FollowUp).all()

@router.post("/followups/{followup_id}/execute", response_model=FollowUpResponse)
def run_followup(followup_id: int, db: Session = Depends(get_db)):
    try:
        fu = execute_followup(db, followup_id)
        return fu
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
