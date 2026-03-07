"""
/api/leads — Lead capture and management
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from models.lead import Lead, LeadCreate, LeadResponse
from services.lead_service import save_lead, notify_agent, get_lead_by_session
from database import get_db
import uuid

router = APIRouter()


@router.post("", response_model=LeadResponse)
async def create_lead(lead_data: LeadCreate, db: Session = Depends(get_db)):
    """Capture a new lead from the chat interface"""
    
    # Check for duplicate by session
    existing = get_lead_by_session(db, lead_data.session_id)
    if existing:
        # Update existing lead with new info
        for key, value in lead_data.dict(exclude_unset=True).items():
            setattr(existing, key, value)
        db.commit()
        db.refresh(existing)
        lead = existing
    else:
        lead = save_lead(db, lead_data)

    # Notify agent (async email)
    try:
        notified = await notify_agent(lead)
        lead.agent_notified = notified
        db.commit()
    except Exception:
        pass  # Don't fail the lead capture if email fails

    return LeadResponse(
        lead_id=lead.id,
        status=lead.status,
        agent_notified=lead.agent_notified
    )


@router.get("/{lead_id}")
async def get_lead(lead_id: str, db: Session = Depends(get_db)):
    """Get a specific lead by ID (for agent dashboard)"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.get("")
async def list_leads(
    status: str = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List leads, optionally filtered by status"""
    query = db.query(Lead)
    if status:
        query = query.filter(Lead.status == status)
    return query.order_by(Lead.created_at.desc()).limit(limit).all()


@router.patch("/{lead_id}/status")
async def update_lead_status(
    lead_id: str,
    status: str,
    db: Session = Depends(get_db)
):
    """Update lead status (for agent workflow)"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    valid_statuses = ["new", "contacted", "quoted", "closed_won", "closed_lost"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {valid_statuses}")
    
    lead.status = status
    db.commit()
    return {"lead_id": lead_id, "status": status}
