import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.database.session import Base
from backend.app.models.models import Business, OutreachStatusEnum, LeadStatusEnum
from backend.app.services.discovery import discover_businesses, collect_evidence_for_business
from backend.app.services.analysis import analyze_business_and_create_lead
from backend.app.services.outreach import generate_outreach_for_lead
from backend.app.services.approval import approve_and_send_outreach, execute_followup
from backend.app.services.seed import seed_db

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    seed_db(session)
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)

def test_outreach_approval_and_followup_flow(db):
    biz = db.query(Business).filter(Business.name.ilike("%Handicrafts%")).first()
    collect_evidence_for_business(db, biz)
    lead = analyze_business_and_create_lead(db, biz.id)

    # 1. Generate Outreach Draft
    outreach = generate_outreach_for_lead(db, lead.id)
    assert outreach.status == OutreachStatusEnum.DRAFT

    # 2. Approve & Send Outreach
    sent_outreach = approve_and_send_outreach(db, outreach.id)
    assert sent_outreach.status == OutreachStatusEnum.SENT
    assert sent_outreach.lead.status == LeadStatusEnum.CONTACTED
    assert len(sent_outreach.followups) == 2

    # 3. Execute Day 4 Follow-up
    fu1 = sent_outreach.followups[0]
    executed_fu = execute_followup(db, fu1.id)
    assert executed_fu.status == "SENT"
    assert sent_outreach.lead.status == LeadStatusEnum.FOLLOW_UP
