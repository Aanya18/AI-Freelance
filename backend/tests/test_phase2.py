import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.database.session import Base
from backend.app.models.models import Business, Evidence, EvidenceTypeEnum
from backend.app.services.discovery import discover_businesses, collect_evidence_for_business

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

def test_business_search_provider(db):
    results = discover_businesses(db, location="Jaipur", industry="Furniture")
    assert len(results) >= 1
    assert any("Furniture" in b.name or "Furniture" in b.industry for b in results)

def test_evidence_collection_fact_signal_hypothesis(db):
    results = discover_businesses(db, location="Jaipur", industry="Manufacturing")
    assert len(results) > 0
    biz = results[0]

    evidence_list = collect_evidence_for_business(db, biz)
    assert len(evidence_list) > 0
    assert biz.status == "RESEARCHED"

    # Verify types
    for ev in evidence_list:
        assert isinstance(ev.evidence_type, EvidenceTypeEnum)
        assert ev.evidence_text is not None
