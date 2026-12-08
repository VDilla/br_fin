from sqlalchemy import Column, String, DateTime, JSON, ForeignKey
from datetime import datetime, timezone
from config.database import Base

class User(Base):
    __tablename__ = "users"
    user_id = Column(String(32), primary_key=True)
    email = Column(String(320), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False, default="")
    course = Column(String(160), nullable=False, default="")
    password_hash = Column(String(256), nullable=False)
    settings = Column(JSON, nullable=False, default=lambda: {"lock": True, "remind": True, "plan": True, "review": True, "ask_pw": False})
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

class AuthSession(Base):
    __tablename__ = "auth_sessions"
    session_id = Column(String(32), primary_key=True)
    user_id = Column(String(32), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = Column(String(64), unique=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    last_seen = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
