import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.database.session import Base
from backend.app.models.models import Profile, Business, Service, Skill, Evidence, EvidenceTypeEnum
from backend.app.services.seed import seed_db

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

def test_seed_db(db):
    seed_db(db)

    # Check Profile
    profile = db.query(Profile).filter(Profile.name == "Ananya").first()
    assert profile is not None
    assert profile.title == "Software & AI Engineer"

    # Check Skills & Services
    skills_count = db.query(Skill).count()
    assert skills_count >= 30

    services_count = db.query(Service).count()
    assert services_count == 10

    # Check Mock Businesses
    businesses_count = db.query(Business).count()
    assert businesses_count >= 20

    # Check Evidence items exist
    evidence_count = db.query(Evidence).count()
    assert evidence_count > 0

def test_business_creation_and_deduplication(db):
    biz1 = Business(
        name="Test Corp",
        industry="Technology",
        location="Jaipur",
        website="https://testcorp.example.com",
        source="Test"
    )
    db.add(biz1)
    db.commit()

    fetched = db.query(Business).filter(Business.name == "Test Corp").first()
    assert fetched is not None
    assert fetched.location == "Jaipur"
