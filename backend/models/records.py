from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Boolean, Text, UniqueConstraint
from datetime import datetime, timezone
from config.database import Base

class Analysis(Base):
    __tablename__ = "analyses"
    analysis_id = Column(String(32), primary_key=True)
    assignment_id = Column(String(32), ForeignKey("assignments.assignment_id", ondelete="CASCADE"), nullable=False, index=True)
    kind = Column(String(20), nullable=False)
    source_document_id = Column(String(32), nullable=True)
    result = Column(JSON, nullable=False, default=dict)
    ai_result = Column(JSON, nullable=True)
    ai_status = Column(String(30), nullable=False, default="not_configured")
    ai_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

class Plan(Base):
    __tablename__ = "plans"
    assignment_id = Column(String(32), ForeignKey("assignments.assignment_id", ondelete="CASCADE"), primary_key=True)
    made = Column(Boolean, default=False, nullable=False)
    due_date = Column(String(30), nullable=True)
    hours_per_week = Column(String(20), nullable=True)
    size = Column(String(20), nullable=True)
    bars = Column(JSON, nullable=False, default=list)
    bars0 = Column(JSON, nullable=False, default=list)
    done_stages = Column(JSON, nullable=False, default=list)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    message_id = Column(String(32), primary_key=True)
    assignment_id = Column(String(32), ForeignKey("assignments.assignment_id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(12), nullable=False)
    text = Column(Text, nullable=False)
    citations = Column(JSON, nullable=False, default=list)
    advice = Column(String(40), nullable=True)

class ChecklistProgress(Base):
    __tablename__ = "checklist_progress"
    __table_args__ = (UniqueConstraint("assignment_id", "key", name="uq_check_assignment_key"),)
    id = Column(String(32), primary_key=True)
    assignment_id = Column(String(32), ForeignKey("assignments.assignment_id", ondelete="CASCADE"), nullable=False, index=True)
    key = Column(String(100), nullable=False)
    label = Column(String(255), nullable=False)
    done = Column(Boolean, default=False, nullable=False)
