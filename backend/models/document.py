from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Integer, Text
from datetime import datetime, timezone
from config.database import Base

class Document(Base):
    __tablename__ = "documents"
    document_id = Column(String(32), primary_key=True)
    user_id = Column(String(32), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    assignment_id = Column(String(32), ForeignKey("assignments.assignment_id", ondelete="CASCADE"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    document_type = Column(String(20), nullable=False)
    document_category = Column(String(20), nullable=False)
    upload_date = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    processing_status = Column(String(30), nullable=False, default="processed")
    extracted_text = Column(Text, nullable=False, default="")
    storage_location = Column(String(80), nullable=False, default="database://extracted-text-only")
    content_hash = Column(String(64), nullable=False)
    page_count = Column(Integer, nullable=False, default=1)
    pages = Column(JSON, nullable=False, default=list)
    chunks = Column(JSON, nullable=False, default=list)
