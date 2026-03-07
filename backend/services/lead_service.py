"""
Lead service — business logic for lead management and agent notifications
"""
from sqlalchemy.orm import Session
from models.lead import Lead, LeadCreate
import os
import httpx
from datetime import datetime


def save_lead(db: Session, lead_data: LeadCreate) -> Lead:
    """Save a new lead to the database"""
    lead = Lead(
        session_id=lead_data.session_id,
        name=lead_data.name,
        email=lead_data.email,
        phone=lead_data.phone,
        zip_code=lead_data.zip_code,
        coverage_interest=lead_data.coverage_interest,
        trigger_reason=lead_data.trigger_reason,
        urgency=lead_data.urgency,
        coverage_score=lead_data.coverage_score,
        identified_gaps=lead_data.identified_gaps,
        conversation_summary=lead_data.conversation_summary,
        tcpa_consent=lead_data.tcpa_consent,
        status="new"
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


def get_lead_by_session(db: Session, session_id: str) -> Lead:
    return db.query(Lead).filter(Lead.session_id == session_id).first()


async def notify_agent(lead: Lead) -> bool:
    """Send email notification to agent via SendGrid"""
    sendgrid_key = os.getenv("SENDGRID_API_KEY")
    agent_email = os.getenv("AGENT_EMAIL", "agents@example.com")
    
    if not sendgrid_key:
        print(f"[DEV MODE] Lead captured: {lead.name} | {lead.email} | {lead.urgency} urgency")
        return True

    gaps_text = "\n".join([f"  • {gap}" for gap in (lead.identified_gaps or [])])
    coverage_types = ", ".join(lead.coverage_interest or [])
    urgency_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(lead.urgency, "⚪")

    email_body = f"""
New Lead from Georgia Insurance AI

{urgency_emoji} Urgency: {lead.urgency.upper()}

CONTACT INFO
Name: {lead.name or 'Not provided'}
Email: {lead.email or 'Not provided'}
Phone: {lead.phone or 'Not provided'}
ZIP Code: {lead.zip_code or 'Not provided'}

COVERAGE CONTEXT
Interested In: {coverage_types or 'Not specified'}
Trigger Reason: {lead.trigger_reason or 'N/A'}
Coverage Score: {lead.coverage_score or 'N/A'}/100
TCPA Consent: {'YES' if lead.tcpa_consent else 'NO'}

IDENTIFIED GAPS
{gaps_text if gaps_text else '  None identified yet'}

CONVERSATION SUMMARY
{lead.conversation_summary or 'No summary available'}

Captured: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}
Lead ID: {lead.id}

---
Georgia Insurance AI Lead System
    """.strip()

    payload = {
        "personalizations": [{"to": [{"email": agent_email}]}],
        "from": {"email": "gia@youragency.com", "name": "Gia - Georgia Insurance AI"},
        "subject": f"{urgency_emoji} New Lead: {lead.name or 'Anonymous'} — {coverage_types or 'Personal Lines'}",
        "content": [{"type": "text/plain", "value": email_body}]
    }

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.sendgrid.com/v3/mail/send",
                json=payload,
                headers={"Authorization": f"Bearer {sendgrid_key}"},
                timeout=10.0
            )
            return resp.status_code == 202
    except Exception as e:
        print(f"Email notification failed: {e}")
        return False
