from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.database.session import get_db
from backend.app.models.models import Business, Evidence
from backend.app.schemas.schemas import BusinessResponse, BusinessCreate, SearchQueryRequest, EvidenceResponse
from backend.app.services.discovery import discover_businesses, collect_evidence_for_business

router = APIRouter()

@router.post("/businesses/search", response_model=List[BusinessResponse])
def search_and_discover_businesses(
    query: SearchQueryRequest,
    db: Session = Depends(get_db)
):
    businesses = discover_businesses(db, query.location, query.industry, query.keywords)
    return businesses

@router.post("/businesses/{business_id}/research", response_model=List[EvidenceResponse])
def research_business(
    business_id: int,
    use_live_scraper: bool = Query(True),
    db: Session = Depends(get_db)
):
    biz = db.query(Business).filter(Business.id == business_id).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business not found")
    evidence_items = collect_evidence_for_business(db, biz, use_live_scraper=use_live_scraper)
    return evidence_items

@router.get("/businesses", response_model=List[BusinessResponse])
def list_businesses(
    location: Optional[str] = Query(None),
    industry: Optional[str] = Query(None),
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(Business)
    if location:
        query = query.filter(Business.location.ilike(f"%{location}%"))
    if industry:
        query = query.filter(Business.industry.ilike(f"%{industry}%"))
    return query.limit(limit).all()

@router.get("/businesses/{business_id}", response_model=BusinessResponse)
def get_business(business_id: int, db: Session = Depends(get_db)):
    biz = db.query(Business).filter(Business.id == business_id).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business not found")
    return biz

@router.post("/businesses", response_model=BusinessResponse)
def create_business(biz_in: BusinessCreate, db: Session = Depends(get_db)):
    existing = db.query(Business).filter(
        Business.name.ilike(biz_in.name),
        Business.location.ilike(biz_in.location)
    ).first()
    if existing:
        return existing

    biz = Business(
        name=biz_in.name,
        industry=biz_in.industry,
        location=biz_in.location,
        website=biz_in.website,
        contact_channel=biz_in.contact_channel,
        source=biz_in.source,
        description=biz_in.description,
        status="NEW"
    )
    db.add(biz)
    db.commit()
    db.refresh(biz)
    return biz
