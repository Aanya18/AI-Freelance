from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.app.database.session import get_db
from backend.app.schemas.schemas import OpportunityResponse, LeadResponse
from backend.app.models.models import Opportunity, Lead
from backend.app.services.analysis import analyze_business_and_create_lead

router = APIRouter()

@router.get("/opportunities", response_model=List[OpportunityResponse])
def list_opportunities(db: Session = Depends(get_db)):
    return db.query(Opportunity).all()

@router.get("/opportunities/{opportunity_id}", response_model=OpportunityResponse)
def get_opportunity(opportunity_id: int, db: Session = Depends(get_db)):
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return opp

@router.get("/leads", response_model=List[LeadResponse])
def list_leads(db: Session = Depends(get_db)):
    return db.query(Lead).all()

@router.get("/leads/{lead_id}", response_model=LeadResponse)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

@router.post("/leads/{business_id}/analyze", response_model=LeadResponse)
def analyze_lead(business_id: int, db: Session = Depends(get_db)):
    try:
        lead = analyze_business_and_create_lead(db, business_id)
        return lead
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
