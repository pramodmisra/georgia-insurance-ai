"""
Lead and Conversation models
SQLAlchemy ORM + Pydantic schemas
"""
from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
import uuid

Base = declarative_base()


# ─────────────────────────────────────────────
# SQLAlchemy ORM Models
# ─────────────────────────────────────────────

class Lead(Base):
    __tablename__ = "leads"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, nullable=False, index=True)

    # Contact info
    name = Column(String, nullable=True)
    email = Column(String, nullable=True, index=True)
    phone = Column(String, nullable=True)
    zip_code = Column(String, nullable=True)

    # Coverage context
    coverage_interest = Column(JSON, default=list)      # ["auto", "home"]
    trigger_reason = Column(String, nullable=True)       # Why they came in
    urgency = Column(String, default="medium")           # high/medium/low
    coverage_score = Column(Integer, nullable=True)      # 0-100
    identified_gaps = Column(JSON, default=list)         # ["flood", "umbrella"]
    conversation_summary = Column(Text, nullable=True)

    # Lead management
    status = Column(String, default="new")               # new/contacted/quoted/closed
    agent_notified = Column(Boolean, default=False)
    tcpa_consent = Column(Boolean, default=False)
    source = Column(String, default="web_chat")

    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, nullable=False, index=True)
    messages = Column(JSON, default=list)
    context = Column(JSON, default=dict)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


# ─────────────────────────────────────────────
# Pydantic Schemas (API request/response)
# ─────────────────────────────────────────────

class LeadCreate(BaseModel):
    session_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    zip_code: Optional[str] = None
    coverage_interest: List[str] = []
    trigger_reason: Optional[str] = None
    urgency: str = "medium"
    coverage_score: Optional[int] = None
    identified_gaps: List[str] = []
    conversation_summary: Optional[str] = None
    tcpa_consent: bool = False


class LeadResponse(BaseModel):
    lead_id: str
    status: str
    agent_notified: bool

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    session_id: str
    message: str
    context: Optional[dict] = None
    conversation_history: List[ChatMessage] = []


class ConversationCreate(BaseModel):
    session_id: str
    messages: List[dict] = []
    context: dict = {}
