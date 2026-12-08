from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from config.database import get_db
from models.user import AuthSession, User
from security import token_hash

def current_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Please sign in to continue.")
    session = db.query(AuthSession).filter(AuthSession.token_hash == token_hash(authorization[7:])).first()
    now = datetime.now(timezone.utc)
    if not session or session.expires_at.replace(tzinfo=timezone.utc) < now:
        raise HTTPException(status_code=401, detail="Your session has expired. Please sign in again.")
    user = db.query(User).filter(User.user_id == session.user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="Please sign in to continue.")
    if (user.settings or {}).get("lock", True) and (now - session.last_seen.replace(tzinfo=timezone.utc)).total_seconds() > 600:
        db.delete(session)
        db.commit()
        raise HTTPException(status_code=401, detail="You were signed out after being inactive.")
    session.last_seen = now
    db.commit()
    return user
