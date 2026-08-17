from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.app.models.models import Lead, Outreach, FollowUp, OutreachStatusEnum, LeadStatusEnum
from backend.app.providers.email.email_provider import get_email_provider

def approve_and_send_outreach(db: Session, outreach_id: int, edited_subject: str = None, edited_body: str = None) -> Outreach:
    outreach = db.query(Outreach).filter(Outreach.id == outreach_id).first()
    if not outreach:
        raise ValueError("Outreach not found")

    if edited_subject:
        outreach.subject = edited_subject
    if edited_body:
        outreach.body = edited_body

    # Send via Email Provider
    email_provider = get_email_provider()
    send_res = email_provider.send_email(
        recipient=outreach.recipient_email or "client@example.com",
        subject=outreach.subject,
        body=outreach.body
    )

    outreach.status = OutreachStatusEnum.SENT
    outreach.sent_at = datetime.utcnow()
    outreach.provider_message_id = send_res.get("provider_message_id")

    # Update Lead status & dates
    lead = outreach.lead
    lead.status = LeadStatusEnum.CONTACTED
    lead.contacted_at = datetime.utcnow()
    lead.next_followup_at = datetime.utcnow() + timedelta(days=4)

    # Schedule FollowUp 1 (Day 4) and FollowUp 2 (Day 8)
    fu1 = FollowUp(
        lead_id=lead.id,
        outreach_id=outreach.id,
        sequence_number=1,
        scheduled_at=datetime.utcnow() + timedelta(days=4),
        status="PENDING",
        notes="First follow-up check on Day 4 if no reply received."
    )
    fu2 = FollowUp(
        lead_id=lead.id,
        outreach_id=outreach.id,
        sequence_number=2,
        scheduled_at=datetime.utcnow() + timedelta(days=8),
        status="PENDING",
        notes="Second follow-up check on Day 8 if no reply received."
    )
    db.add(fu1)
    db.add(fu2)

    db.commit()
    db.refresh(outreach)
    return outreach

def reject_outreach_draft(db: Session, outreach_id: int) -> Outreach:
    outreach = db.query(Outreach).filter(Outreach.id == outreach_id).first()
    if not outreach:
        raise ValueError("Outreach not found")

    outreach.status = OutreachStatusEnum.REJECTED
    outreach.lead.status = LeadStatusEnum.REJECTED
    db.commit()
    db.refresh(outreach)
    return outreach

def execute_followup(db: Session, followup_id: int) -> FollowUp:
    fu = db.query(FollowUp).filter(FollowUp.id == followup_id).first()
    if not fu:
        raise ValueError("FollowUp not found")

    # Check if lead replied or opt-out -> cancel followups
    lead = fu.lead
    if lead.status in [LeadStatusEnum.REPLIED, LeadStatusEnum.INTERESTED, LeadStatusEnum.NOT_INTERESTED, LeadStatusEnum.CLOSED]:
        fu.status = "CANCELLED"
        fu.notes = f"Follow-up cancelled because lead status is {lead.status}."
        db.commit()
        db.refresh(fu)
        return fu

    # Send FollowUp Email
    email_provider = get_email_provider()
    fu_subject = f"Re: {fu.outreach.subject}"
    fu_body = f"Hi team,\n\nFollowing up on my previous note regarding {fu.lead.business.name}'s operational workflow. Let me know if you'd be open to a brief conversation.\n\nBest,\nAnanya"

    email_provider.send_email(
        recipient=fu.outreach.recipient_email or "client@example.com",
        subject=fu_subject,
        body=fu_body
    )

    fu.status = "SENT"
    fu.sent_at = datetime.utcnow()
    lead.status = LeadStatusEnum.FOLLOW_UP
    db.commit()
    db.refresh(fu)
    return fu
