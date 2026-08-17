from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class AgentState(BaseModel):
    business_id: int
    business_name: str
    industry: str
    location: str
    website: Optional[str] = None
    contact_channel: Optional[str] = None

    # Evidence & Analysis
    evidence_items: List[Dict[str, Any]] = []
    business_summary: Optional[str] = None

    # Opportunities & Matching
    opportunity: Optional[Dict[str, Any]] = None
    validated: bool = False
    validation_reason: Optional[str] = None
    matched_service_id: Optional[int] = None
    matched_service_title: Optional[str] = None
    relevant_skills: List[str] = []

    # Scoring
    score: float = 0.0
    classification: str = "LOW"

    # Outreach
    outreach_subject: Optional[str] = None
    outreach_body: Optional[str] = None
    compliance_passed: bool = False
