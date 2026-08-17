import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.database.session import Base
from backend.app.models.models import Business, Evidence, EvidenceTypeEnum, LeadClassificationEnum
from backend.app.services.discovery import discover_businesses, collect_evidence_for_business
from backend.app.services.analysis import analyze_business_and_create_lead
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

def test_langgraph_analysis_pipeline(db):
    biz = db.query(Business).filter(Business.name.ilike("%Handicrafts%")).first()
    assert biz is not None

    collect_evidence_for_business(db, biz)
    lead = analyze_business_and_create_lead(db, biz.id)

    assert lead is not None
    assert lead.score > 0
    assert lead.opportunity is not None
    assert lead.recommended_service is not None
    assert lead.classification in [LeadClassificationEnum.HIGH, LeadClassificationEnum.MEDIUM, LeadClassificationEnum.LOW]
