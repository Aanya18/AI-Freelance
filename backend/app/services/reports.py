from datetime import datetime, date
from sqlalchemy.orm import Session
from backend.app.models.models import (
    Business, Lead, Outreach, FollowUp, DailyReport,
    LeadClassificationEnum, OutreachStatusEnum
)

def generate_daily_report(db: Session, report_date_str: str = None) -> DailyReport:
    if not report_date_str:
        report_date_str = date.today().isoformat()

    # Check if report already exists for today
    existing = db.query(DailyReport).filter(DailyReport.report_date == report_date_str).first()

    total_businesses = db.query(Business).count()
    qualified_leads = db.query(Lead).filter(Lead.score >= 70).count()
    high_priority_leads = db.query(Lead).filter(Lead.classification == LeadClassificationEnum.HIGH).count()
    outreach_prepared = db.query(Outreach).filter(Outreach.status == OutreachStatusEnum.DRAFT).count()
    outreach_sent = db.query(Outreach).filter(Outreach.status == OutreachStatusEnum.SENT).count()
    followups_due = db.query(FollowUp).filter(FollowUp.status == "PENDING").count()

    summary_json = {
        "report_date": report_date_str,
        "businesses_researched": total_businesses,
        "qualified_leads": qualified_leads,
        "high_priority_leads": high_priority_leads,
        "outreach_prepared": outreach_prepared,
        "outreach_sent": outreach_sent,
        "followups_due": followups_due,
        "replies": 0,
        "interested_leads": 0
    }

    # Top 5 Opportunities
    top_leads = db.query(Lead).order_by(Lead.score.desc()).limit(5).all()
    top_opportunities = []

    for l in top_leads:
        ev_summary = [e.evidence_text for e in l.business.evidence_items[:2]] if l.business and l.business.evidence_items else []
        top_opportunities.append({
            "business_name": l.business.name if l.business else "Unknown",
            "score": l.score,
            "opportunity": l.opportunity.potential_problem if l.opportunity else "Workflow automation",
            "recommended_service": l.recommended_service.title if l.recommended_service else "Software Engineering",
            "evidence": ev_summary,
            "next_action": "Approve outreach draft" if l.outreaches else "Generate outreach"
        })

    if existing:
        existing.summary_json = summary_json
        existing.top_opportunities_json = top_opportunities
        db.commit()
        db.refresh(existing)
        return existing

    report = DailyReport(
        report_date=report_date_str,
        summary_json=summary_json,
        top_opportunities_json=top_opportunities
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
