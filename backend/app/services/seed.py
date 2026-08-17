import json
import os
import pandas as pd
from sqlalchemy.orm import Session
from backend.app.database.session import engine, SessionLocal, Base
from backend.app.models.models import (
    Profile, Skill, Service, Business, Source, Evidence,
    EvidenceTypeEnum, Lead, Opportunity, Outreach, FollowUp
)

SKILLS_SEED = [
    # Programming
    {"category": "Programming", "name": "Python"},
    {"category": "Programming", "name": "SQL"},
    # Backend
    {"category": "Backend", "name": "FastAPI"},
    {"category": "Backend", "name": "Flask"},
    {"category": "Backend", "name": "REST APIs"},
    {"category": "Backend", "name": "SQLAlchemy"},
    # Frontend
    {"category": "Frontend", "name": "React"},
    {"category": "Frontend", "name": "Next.js"},
    {"category": "Frontend", "name": "HTML/CSS"},
    # Databases
    {"category": "Databases", "name": "PostgreSQL"},
    {"category": "Databases", "name": "MySQL"},
    {"category": "Databases", "name": "SQLite"},
    # AI/ML
    {"category": "AI/ML", "name": "LLMs"},
    {"category": "AI/ML", "name": "RAG"},
    {"category": "AI/ML", "name": "LangGraph"},
    {"category": "AI/ML", "name": "Tool-calling agents"},
    {"category": "AI/ML", "name": "Transformers"},
    {"category": "AI/ML", "name": "Hugging Face"},
    {"category": "AI/ML", "name": "PyTorch"},
    {"category": "AI/ML", "name": "TensorFlow"},
    {"category": "AI/ML", "name": "Scikit-learn"},
    {"category": "AI/ML", "name": "NLP"},
    {"category": "AI/ML", "name": "OCR"},
    {"category": "AI/ML", "name": "Document AI"},
    {"category": "AI/ML", "name": "Computer Vision"},
    {"category": "AI/ML", "name": "YOLO"},
    {"category": "AI/ML", "name": "OpenCV"},
    # AI Infrastructure
    {"category": "AI Infrastructure", "name": "vLLM"},
    {"category": "AI Infrastructure", "name": "Self-hosted/open models"},
    # Automation
    {"category": "Automation", "name": "Python automation"},
    {"category": "Automation", "name": "Playwright"},
    {"category": "Automation", "name": "Selenium"},
    # Other
    {"category": "Other", "name": "Pandas"},
    {"category": "Other", "name": "Data processing"},
    {"category": "Other", "name": "Dashboards"},
    {"category": "Other", "name": "Excel workflow automation"}
]

SERVICES_SEED = [
    {
        "title": "Excel/Manual Workflow → Web Application",
        "description": "Convert error-prone spreadsheet processes into multi-user web portals with database storage, validation, and role access.",
        "key_skills": ["Python", "FastAPI", "React", "PostgreSQL", "SQLAlchemy"],
        "target_problems": ["Manual Excel-based workflows", "Multiple branches using disconnected processes", "Lack of digital workflow systems"]
    },
    {
        "title": "Business Process Automation",
        "description": "Automate end-to-end operational workflows connecting forms, APIs, notifications, and internal tracking.",
        "key_skills": ["Python automation", "FastAPI", "REST APIs", "Playwright"],
        "target_problems": ["Repetitive administrative workflows", "Manual data transfer between systems", "Manual lead handling"]
    },
    {
        "title": "Data-Entry Automation",
        "description": "Eliminate manual data copying with scriptable automated input pipelines and validation rules.",
        "key_skills": ["Python", "Pandas", "Playwright", "Selenium"],
        "target_problems": ["Repetitive data entry", "Manual data transfer between systems"]
    },
    {
        "title": "Document AI / OCR / Data Extraction",
        "description": "Extract structured data automatically from unstructured PDFs, invoices, receipts, purchase orders, and scanned forms.",
        "key_skills": ["OCR", "Document AI", "LLMs", "Python", "FastAPI"],
        "target_problems": ["Document-heavy workflows", "PDF/invoice/form processing"]
    },
    {
        "title": "RAG / Private Knowledge Assistant",
        "description": "Build secure search and conversational assistants over internal company docs, SOPs, and archives.",
        "key_skills": ["RAG", "LLMs", "LangGraph", "Python", "FastAPI"],
        "target_problems": ["Lack of centralized business information", "Manual information searching"]
    },
    {
        "title": "AI Customer Support / FAQ Assistant",
        "description": "Deploy intelligent automated agents to answer client product/service queries 24/7 across web or email channels.",
        "key_skills": ["LLMs", "Tool-calling agents", "FastAPI", "NLP"],
        "target_problems": ["Repetitive customer questions", "Manual lead handling"]
    },
    {
        "title": "Computer Vision / Counting / Quality Inspection",
        "description": "Automate visual product counting, defect detection, and quality inspection using camera feeds or images.",
        "key_skills": ["Computer Vision", "YOLO", "OpenCV", "PyTorch"],
        "target_problems": ["Manual counting", "Image/video inspection", "Inventory/record management"]
    },
    {
        "title": "Business Dashboards & Analytics Reporting",
        "description": "Build real-time executive dashboards aggregating data from multiple databases and operational tools.",
        "key_skills": ["Dashboards", "React", "Pandas", "SQL", "FastAPI"],
        "target_problems": ["Manual reporting", "Lack of dashboards"]
    },
    {
        "title": "API & System Integration Systems",
        "description": "Connect isolated software applications through robust REST APIs and webhooks.",
        "key_skills": ["FastAPI", "REST APIs", "Python", "SQLAlchemy"],
        "target_problems": ["Multiple branches using disconnected processes", "Manual data transfer between systems"]
    },
    {
        "title": "Custom LLM & AI Workflows",
        "description": "Tailored multi-step agentic workflows using LangGraph and tool calling for specific business requirements.",
        "key_skills": ["LangGraph", "LLMs", "Tool-calling agents", "Python"],
        "target_problems": ["Repetitive administrative workflows", "Manual information searching"]
    }
]

def seed_db(db: Session):
    Base.metadata.create_all(bind=engine)

    # 1. Profile
    profile = db.query(Profile).first()
    if not profile:
        profile = Profile(
            name="Ananya",
            title="Software & AI Engineer",
            bio="Freelance software engineer specializing in business automation, Document AI, custom LLM workflows, and full-stack web solutions.",
            email="ananya@example.com"
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)

    # 2. Skills
    if db.query(Skill).count() == 0:
        for sk in SKILLS_SEED:
            db.add(Skill(profile_id=profile.id, category=sk["category"], name=sk["name"]))
        db.commit()

    # 3. Services
    if db.query(Service).count() == 0:
        for srv in SERVICES_SEED:
            db.add(Service(
                profile_id=profile.id,
                title=srv["title"],
                description=srv["description"],
                key_skills=srv["key_skills"],
                target_problems=srv["target_problems"]
            ))
        db.commit()

    # 4. Mock Businesses & Evidence
    possible_paths = [
        os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "mock_businesses.json"),
        os.path.join(os.path.dirname(__file__), "..", "..", "data", "mock_businesses.json"),
        "data/mock_businesses.json"
    ]
    json_file = next((p for p in possible_paths if os.path.exists(p)), None)

    if json_file and db.query(Business).count() == 0:
        with open(json_file, "r") as f:
            businesses_data = json.load(f)

        for b_data in businesses_data:
            biz = Business(
                name=b_data["name"],
                industry=b_data["industry"],
                location=b_data["location"],
                website=b_data.get("website"),
                contact_channel=b_data.get("contact_channel"),
                source=b_data.get("source", "Mock"),
                description=b_data.get("description"),
                status="NEW"
            )
            db.add(biz)
            db.commit()
            db.refresh(biz)

            if b_data.get("website"):
                src = Source(
                    business_id=biz.id,
                    source_type="WEBSITE",
                    url=b_data["website"],
                    title="Official Website"
                )
                db.add(src)

            for ev in b_data.get("public_evidence", []):
                ev_type = EvidenceTypeEnum[ev["evidence_type"]]
                evidence = Evidence(
                    business_id=biz.id,
                    source_type=ev.get("source_type", "WEBSITE"),
                    source_url=ev.get("url"),
                    source_title=ev.get("title"),
                    evidence_text=ev["evidence_text"],
                    evidence_type=ev_type,
                    confidence=ev.get("confidence", 0.8)
                )
                db.add(evidence)
            db.commit()

    print("Database seeding completed successfully.")

def export_db_to_excel(db: Session, filepath: str = "data/backup/system_data.xlsx"):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
        # Profile
        profiles = db.query(Profile).all()
        pd.DataFrame([{
            "id": p.id, "name": p.name, "title": p.title, "email": p.email, "bio": p.bio
        } for p in profiles]).to_excel(writer, sheet_name="Profiles", index=False)

        # Businesses
        businesses = db.query(Business).all()
        pd.DataFrame([{
            "id": b.id, "name": b.name, "industry": b.industry, "location": b.location,
            "website": b.website, "contact_channel": b.contact_channel, "source": b.source,
            "status": b.status, "description": b.description, "created_at": str(b.created_at)
        } for b in businesses]).to_excel(writer, sheet_name="Businesses", index=False)

        # Evidence
        evidence = db.query(Evidence).all()
        pd.DataFrame([{
            "id": e.id, "business_id": e.business_id, "source_type": e.source_type,
            "source_url": e.source_url, "evidence_text": e.evidence_text,
            "evidence_type": e.evidence_type.value if hasattr(e.evidence_type, "value") else str(e.evidence_type),
            "confidence": e.confidence
        } for e in evidence]).to_excel(writer, sheet_name="Evidence", index=False)

        # Opportunities
        opps = db.query(Opportunity).all()
        pd.DataFrame([{
            "id": o.id, "business_id": o.business_id, "potential_problem": o.potential_problem,
            "why_it_matters": o.why_it_matters, "confidence": o.confidence
        } for o in opps]).to_excel(writer, sheet_name="Opportunities", index=False)

        # Leads
        leads = db.query(Lead).all()
        pd.DataFrame([{
            "id": l.id, "business_id": l.business_id, "opportunity_id": l.opportunity_id,
            "recommended_service_id": l.recommended_service_id, "score": l.score,
            "classification": l.classification.value if hasattr(l.classification, "value") else str(l.classification),
            "status": l.status.value if hasattr(l.status, "value") else str(l.status),
            "created_at": str(l.created_at)
        } for l in leads]).to_excel(writer, sheet_name="Leads", index=False)

    return filepath

if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed_db(db)
    finally:
        db.close()
