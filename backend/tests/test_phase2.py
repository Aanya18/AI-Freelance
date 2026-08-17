import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.database.session import Base
from backend.app.models.models import Business, Evidence, EvidenceTypeEnum
from backend.app.services.discovery import collect_evidence_for_business

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)

def test_business_creation(db):
    biz = Business(
        name="Jaipur Furniture Works",
        industry="Furniture",
        location="Jaipur",
        website="https://jaipurfurniture.example.com",
        source="Test"
    )
    db.add(biz)
    db.commit()
    fetched = db.query(Business).filter(Business.name == "Jaipur Furniture Works").first()
    assert fetched is not None

def test_evidence_collection_fact_signal_hypothesis(db):
    biz = Business(
        name="Rajputana Auto Components",
        industry="Manufacturing",
        location="Jaipur",
        website="http://rajputanaauto.example.com",
        source="Test"
    )
    db.add(biz)
    db.commit()

    evidence_list = collect_evidence_for_business(db, biz)
    assert len(evidence_list) > 0
    assert biz.status == "RESEARCHED"

    for ev in evidence_list:
        assert isinstance(ev.evidence_type, EvidenceTypeEnum)
        assert ev.evidence_text is not None
