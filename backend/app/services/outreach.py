from sqlalchemy.orm import Session
from backend.app.models.models import Lead, Outreach, OutreachStatusEnum, LeadClassificationEnum
from backend.app.providers.llm.llm_provider import get_llm_provider

def generate_outreach_for_lead(db: Session, lead_id: int) -> Outreach:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise ValueError("Lead not found")

    if lead.classification == LeadClassificationEnum.LOW:
        raise ValueError("Cannot generate outreach for LOW quality leads")

    # Check for existing draft
    existing = db.query(Outreach).filter(Outreach.lead_id == lead_id).first()
    if existing and existing.status == OutreachStatusEnum.DRAFT:
        return existing

    llm = get_llm_provider()
    prompt = f"""
    Generate personalized freelance client outreach message:
    Business: {lead.business.name}
    Industry: {lead.business.industry}
    Location: {lead.business.location}
    Opportunity: {lead.opportunity.potential_problem if lead.opportunity else 'Workflow optimization'}
    Recommended Service: {lead.recommended_service.title if lead.recommended_service else 'Software Automation'}

    Format:
    Observation -> Potential problem -> Relevant solution -> Value -> Low-pressure CTA.

    Strict Rules:
    - Never lie or fabricate facts.
    - Do not claim prior work or unconfirmed internal knowledge.
    - Keep tone friendly, consultative, and professional.

    Return JSON with keys 'subject' and 'body'.
    """
    res = llm.generate_json(prompt)
    subject = res.get("subject", f"Workflow automation inquiry for {lead.business.name}")
    body = res.get("body", "")

    recipient_email = lead.business.contact_channel if "@" in (lead.business.contact_channel or "") else f"contact@{lead.business.name.lower().replace(' ', '')}.com"

    outreach = Outreach(
        lead_id=lead.id,
        recipient_email=recipient_email,
        subject=subject,
        body=body,
        status=OutreachStatusEnum.DRAFT
    )
    db.add(outreach)
    db.commit()
    db.refresh(outreach)

    return outreach
