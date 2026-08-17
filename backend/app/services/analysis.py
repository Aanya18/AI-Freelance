from sqlalchemy.orm import Session
from backend.app.models.models import Business, Opportunity, Lead, Service, Evidence, LeadStatusEnum, LeadClassificationEnum
from backend.app.agents.graph import lead_agent_graph
from backend.app.agents.state import AgentState

def analyze_business_and_create_lead(db: Session, business_id: int) -> Lead:
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        raise ValueError("Business not found")

    evidence_items = db.query(Evidence).filter(Evidence.business_id == business_id).all()
    ev_dicts = [{
        "source_type": e.source_type,
        "source_url": e.source_url,
        "evidence_text": e.evidence_text,
        "evidence_type": e.evidence_type.value if hasattr(e.evidence_type, "value") else str(e.evidence_type),
        "confidence": e.confidence
    } for e in evidence_items]

    # Initial Agent State
    initial_state = AgentState(
        business_id=business.id,
        business_name=business.name,
        industry=business.industry,
        location=business.location,
        website=business.website,
        contact_channel=business.contact_channel,
        evidence_items=ev_dicts
    )

    # Invoke LangGraph workflow
    final_state_dict = lead_agent_graph.invoke(initial_state)

    # Extract results
    opp_data = final_state_dict.get("opportunity") or {}
    potential_prob = opp_data.get("potential_problem", "Operational process optimization opportunity")
    why_it_matters = opp_data.get("why_it_matters", "Improves daily workflow productivity")
    conf = opp_data.get("confidence", "Medium")

    # Create Opportunity
    opp = Opportunity(
        business_id=business.id,
        potential_problem=potential_prob,
        why_it_matters=why_it_matters,
        confidence=conf
    )
    db.add(opp)
    db.commit()
    db.refresh(opp)

    # Match Service in DB
    service_title = final_state_dict.get("matched_service_title")
    matched_service = db.query(Service).filter(Service.title.ilike(f"%{service_title}%")).first() if service_title else None

    # Status determination
    raw_class = final_state_dict.get("classification", "LOW")
    classification = LeadClassificationEnum[raw_class]
    score = final_state_dict.get("score", 50.0)

    if classification == LeadClassificationEnum.LOW:
        status = LeadStatusEnum.REJECTED
    else:
        status = LeadStatusEnum.OUTREACH_READY

    # Create Lead
    lead = Lead(
        business_id=business.id,
        opportunity_id=opp.id,
        recommended_service_id=matched_service.id if matched_service else None,
        confidence=conf,
        score=score,
        classification=classification,
        status=status
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)

    return lead
