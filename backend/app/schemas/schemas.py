from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any
from datetime import datetime
from backend.app.models.models import EvidenceTypeEnum, LeadStatusEnum, LeadClassificationEnum, OutreachStatusEnum

class SkillBase(BaseModel):
    category: str
    name: str

class SkillCreate(SkillBase):
    pass

class SkillResponse(SkillBase):
    id: int
    profile_id: int
    model_config = ConfigDict(from_attributes=True)

class ServiceBase(BaseModel):
    title: str
    description: str
    key_skills: List[str] = []
    target_problems: List[str] = []

class ServiceCreate(ServiceBase):
    pass

class ServiceResponse(ServiceBase):
    id: int
    profile_id: int
    model_config = ConfigDict(from_attributes=True)

class ProfileBase(BaseModel):
    name: str
    title: str
    bio: Optional[str] = None
    email: str

class ProfileResponse(ProfileBase):
    id: int
    created_at: datetime
    skills: List[SkillResponse] = []
    services: List[ServiceResponse] = []
    model_config = ConfigDict(from_attributes=True)

class SourceResponse(BaseModel):
    id: int
    source_type: str
    url: Optional[str] = None
    title: Optional[str] = None
    fetched_at: datetime
    model_config = ConfigDict(from_attributes=True)

class EvidenceBase(BaseModel):
    source_type: str
    source_url: Optional[str] = None
    source_title: Optional[str] = None
    evidence_text: str
    evidence_type: EvidenceTypeEnum
    confidence: float = 0.8

class EvidenceCreate(EvidenceBase):
    business_id: int

class EvidenceResponse(EvidenceBase):
    id: int
    business_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class OpportunityBase(BaseModel):
    potential_problem: str
    why_it_matters: Optional[str] = None
    confidence: str = "Medium"

class OpportunityCreate(OpportunityBase):
    business_id: int

class OpportunityResponse(OpportunityBase):
    id: int
    business_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class BusinessBase(BaseModel):
    name: str
    industry: str
    location: str
    website: Optional[str] = None
    contact_channel: Optional[str] = None
    source: str = "Mock"
    description: Optional[str] = None

class BusinessCreate(BusinessBase):
    pass

class BusinessResponse(BusinessBase):
    id: int
    status: str
    created_at: datetime
    sources: List[SourceResponse] = []
    evidence_items: List[EvidenceResponse] = []
    opportunities: List[OpportunityResponse] = []
    model_config = ConfigDict(from_attributes=True)

class SearchQueryRequest(BaseModel):
    location: str
    industry: str
    keywords: Optional[str] = None

class LeadResponse(BaseModel):
    id: int
    business_id: int
    opportunity_id: Optional[int] = None
    recommended_service_id: Optional[int] = None
    confidence: str
    score: float
    classification: LeadClassificationEnum
    status: LeadStatusEnum
    created_at: datetime
    contacted_at: Optional[datetime] = None
    next_followup_at: Optional[datetime] = None
    business: BusinessResponse
    opportunity: Optional[OpportunityResponse] = None
    recommended_service: Optional[ServiceResponse] = None
    model_config = ConfigDict(from_attributes=True)

class OutreachBase(BaseModel):
    recipient_email: Optional[str] = None
    subject: str
    body: str

class OutreachResponse(OutreachBase):
    id: int
    lead_id: int
    status: OutreachStatusEnum
    sent_at: Optional[datetime] = None
    provider_message_id: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class FollowUpResponse(BaseModel):
    id: int
    lead_id: int
    outreach_id: int
    sequence_number: int
    scheduled_at: datetime
    sent_at: Optional[datetime] = None
    status: str
    notes: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class DailyReportResponse(BaseModel):
    id: int
    report_date: str
    summary_json: Any
    top_opportunities_json: Any
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
