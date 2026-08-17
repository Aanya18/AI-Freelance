import json
import os
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.app.models.models import Business, Source, Evidence, EvidenceTypeEnum
from backend.app.providers.search.search_provider import MockBusinessSearchProvider
from backend.app.providers.research.research_provider import MockWebsiteResearchProvider, RealWebsiteResearchProvider

def load_mock_dataset() -> List[Dict[str, Any]]:
    possible_paths = [
        os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "mock_businesses.json"),
        os.path.join(os.path.dirname(__file__), "..", "..", "data", "mock_businesses.json"),
        "data/mock_businesses.json"
    ]
    filepath = next((p for p in possible_paths if os.path.exists(p)), "data/mock_businesses.json")
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return json.load(f)
    return []

def discover_businesses(
    db: Session,
    location: str,
    industry: str,
    keywords: Optional[str] = None
) -> List[Business]:
    mock_data = load_mock_dataset()
    search_provider = MockBusinessSearchProvider(mock_data)
    results = search_provider.search_businesses(location, industry, keywords)

    discovered = []
    for item in results:
        # Deduplication check by name + location
        existing = db.query(Business).filter(
            Business.name.ilike(item["name"]),
            Business.location.ilike(item["location"])
        ).first()

        if existing:
            discovered.append(existing)
        else:
            biz = Business(
                name=item["name"],
                industry=item["industry"],
                location=item["location"],
                website=item.get("website"),
                contact_channel=item.get("contact_channel"),
                source=item.get("source", "MockSearch"),
                description=item.get("description"),
                status="NEW"
            )
            db.add(biz)
            db.commit()
            db.refresh(biz)
            discovered.append(biz)

    return discovered

def collect_evidence_for_business(db: Session, business: Business, use_live_scraper: bool = False) -> List[Evidence]:
    mock_data = load_mock_dataset()

    if use_live_scraper and business.website and business.website.startswith("http"):
        research_provider = RealWebsiteResearchProvider()
    else:
        research_provider = MockWebsiteResearchProvider(mock_data)

    pages = research_provider.fetch_public_pages(business.website, business.name)

    collected = []
    for p in pages:
        src = Source(
            business_id=business.id,
            source_type=p["source_type"],
            url=p.get("url"),
            title=p.get("title")
        )
        db.add(src)

        raw_ev_type = str(p.get("evidence_type", "SIGNAL")).upper()
        if raw_ev_type not in EvidenceTypeEnum.__members__:
            raw_ev_type = "SIGNAL"
        ev_type = EvidenceTypeEnum[raw_ev_type]

        existing_ev = db.query(Evidence).filter(
            Evidence.business_id == business.id,
            Evidence.evidence_text == p["content"]
        ).first()

        if existing_ev:
            collected.append(existing_ev)
        else:
            ev = Evidence(
                business_id=business.id,
                source_type=p["source_type"],
                source_url=p.get("url"),
                source_title=p.get("title"),
                evidence_text=p["content"],
                evidence_type=ev_type,
                confidence=float(p.get("confidence", 0.8))
            )
            db.add(ev)
            db.commit()
            db.refresh(ev)
            collected.append(ev)

    business.status = "RESEARCHED"
    db.commit()
    return collected
