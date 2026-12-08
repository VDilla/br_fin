from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from datetime import datetime, timezone
from config.database import Base

class Assignment(Base):
    __tablename__ = "assignments"
    assignment_id = Column(String(32), primary_key=True)
    user_id = Column(String(32), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    rubric_mode = Column(String(8), nullable=False, default="sep")
    step = Column(String(24), nullable=False, default="Read")
    plan = Column(JSON, nullable=False, default=dict)
    checks = Column(JSON, nullable=False, default=list)
    messages = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
