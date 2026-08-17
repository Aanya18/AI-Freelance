from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.app.database.session import get_db
from backend.app.models.models import Profile, Service, Skill
from backend.app.schemas.schemas import ProfileResponse, ServiceResponse, ServiceCreate

router = APIRouter()

@router.get("/profile", response_model=ProfileResponse)
def get_profile(db: Session = Depends(get_db)):
    profile = db.query(Profile).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile

@router.get("/services", response_model=List[ServiceResponse])
def get_services(db: Session = Depends(get_db)):
    return db.query(Service).all()

@router.post("/services", response_model=ServiceResponse)
def create_service(service_in: ServiceCreate, db: Session = Depends(get_db)):
    profile = db.query(Profile).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    srv = Service(
        profile_id=profile.id,
        title=service_in.title,
        description=service_in.description,
        key_skills=service_in.key_skills,
        target_problems=service_in.target_problems
    )
    db.add(srv)
    db.commit()
    db.refresh(srv)
    return srv
