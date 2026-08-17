from datetime import datetime
import enum
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, Enum, JSON
from sqlalchemy.orm import relationship
from backend.app.database.session import Base

class EvidenceTypeEnum(str, enum.Enum):
    FACT = "FACT"
    SIGNAL = "SIGNAL"
    HYPOTHESIS = "HYPOTHESIS"

class LeadStatusEnum(str, enum.Enum):
    NEW = "NEW"
    RESEARCHING = "RESEARCHING"
    QUALIFIED = "QUALIFIED"
    REJECTED = "REJECTED"
    OUTREACH_READY = "OUTREACH_READY"
    CONTACTED = "CONTACTED"
    FOLLOW_UP = "FOLLOW_UP"
    REPLIED = "REPLIED"
    INTERESTED = "INTERESTED"
    NOT_INTERESTED = "NOT_INTERESTED"
    CLOSED = "CLOSED"

class LeadClassificationEnum(str, enum.Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

class OutreachStatusEnum(str, enum.Enum):
    DRAFT = "DRAFT"
    APPROVED = "APPROVED"
    SENT = "SENT"
    REJECTED = "REJECTED"

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, default="Ananya")
    title = Column(String, nullable=False, default="Software & AI Engineer")
    bio = Column(Text, nullable=True)
    email = Column(String, nullable=False, default="ananya@example.com")
    created_at = Column(DateTime, default=datetime.utcnow)

    skills = relationship("Skill", back_populates="profile", cascade="all, delete-orphan")
    services = relationship("Service", back_populates="profile", cascade="all, delete-orphan")

class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"))
    category = Column(String, nullable=False) # e.g. Programming, Backend, AI/ML
    name = Column(String, nullable=False)

    profile = relationship("Profile", back_populates="skills")

class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"))
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    key_skills = Column(JSON, default=list) # List of skill names
    target_problems = Column(JSON, default=list) # List of problem descriptions

    profile = relationship("Profile", back_populates="services")

class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    industry = Column(String, nullable=False, index=True)
    location = Column(String, nullable=False)
    website = Column(String, nullable=True)
    contact_channel = Column(String, nullable=True)
    source = Column(String, nullable=False, default="Mock")
    description = Column(Text, nullable=True)
    status = Column(String, nullable=False, default="NEW")
    created_at = Column(DateTime, default=datetime.utcnow)

    sources = relationship("Source", back_populates="business", cascade="all, delete-orphan")
    evidence_items = relationship("Evidence", back_populates="business", cascade="all, delete-orphan")
    opportunities = relationship("Opportunity", back_populates="business", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="business", cascade="all, delete-orphan")

class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id", ondelete="CASCADE"))
    source_type = Column(String, nullable=False) # e.g. WEBSITE, DIRECTORY
    url = Column(String, nullable=True)
    title = Column(String, nullable=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="sources")

class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id", ondelete="CASCADE"))
    source_type = Column(String, nullable=False)
    source_url = Column(String, nullable=True)
    source_title = Column(String, nullable=True)
    evidence_text = Column(Text, nullable=False)
    evidence_type = Column(Enum(EvidenceTypeEnum), nullable=False)
    confidence = Column(Float, default=0.8)
    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="evidence_items")

class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id", ondelete="CASCADE"))
    potential_problem = Column(Text, nullable=False)
    why_it_matters = Column(Text, nullable=True)
    confidence = Column(String, nullable=False, default="Medium") # Low, Medium, High
    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="opportunities")
    leads = relationship("Lead", back_populates="opportunity", cascade="all, delete-orphan")

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id", ondelete="CASCADE"))
    opportunity_id = Column(Integer, ForeignKey("opportunities.id", ondelete="SET NULL"), nullable=True)
    recommended_service_id = Column(Integer, ForeignKey("services.id", ondelete="SET NULL"), nullable=True)
    confidence = Column(String, nullable=False, default="Medium")
    score = Column(Float, nullable=False, default=0.0) # 0-100
    classification = Column(Enum(LeadClassificationEnum), nullable=False, default=LeadClassificationEnum.LOW)
    status = Column(Enum(LeadStatusEnum), nullable=False, default=LeadStatusEnum.NEW)
    created_at = Column(DateTime, default=datetime.utcnow)
    contacted_at = Column(DateTime, nullable=True)
    next_followup_at = Column(DateTime, nullable=True)

    business = relationship("Business", back_populates="leads")
    opportunity = relationship("Opportunity", back_populates="leads")
    recommended_service = relationship("Service")
    outreaches = relationship("Outreach", back_populates="lead", cascade="all, delete-orphan")
    followups = relationship("FollowUp", back_populates="lead", cascade="all, delete-orphan")
    replies = relationship("Reply", back_populates="lead", cascade="all, delete-orphan")

class Outreach(Base):
    __tablename__ = "outreaches"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"))
    recipient_email = Column(String, nullable=True)
    subject = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    status = Column(Enum(OutreachStatusEnum), nullable=False, default=OutreachStatusEnum.DRAFT)
    sent_at = Column(DateTime, nullable=True)
    provider_message_id = Column(String, nullable=True)

    lead = relationship("Lead", back_populates="outreaches")
    followups = relationship("FollowUp", back_populates="outreach")

class FollowUp(Base):
    __tablename__ = "followups"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"))
    outreach_id = Column(Integer, ForeignKey("outreaches.id", ondelete="CASCADE"))
    sequence_number = Column(Integer, nullable=False, default=1)
    scheduled_at = Column(DateTime, nullable=False)
    sent_at = Column(DateTime, nullable=True)
    status = Column(String, nullable=False, default="PENDING") # PENDING, SENT, CANCELLED
    notes = Column(Text, nullable=True)

    lead = relationship("Lead", back_populates="followups")
    outreach = relationship("Outreach", back_populates="followups")

class Reply(Base):
    __tablename__ = "replies"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"))
    received_at = Column(DateTime, default=datetime.utcnow)
    content = Column(Text, nullable=False)
    sentiment = Column(String, nullable=False, default="NEUTRAL") # INTERESTED, NOT_INTERESTED, OPT_OUT, NEUTRAL

    lead = relationship("Lead", back_populates="replies")

class DailyReport(Base):
    __tablename__ = "daily_reports"

    id = Column(Integer, primary_key=True, index=True)
    report_date = Column(String, nullable=False, unique=True)
    summary_json = Column(JSON, nullable=False)
    top_opportunities_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
