"""FastAPI backend, designed to run inside the Streamlit process."""
from __future__ import annotations
import uuid, hashlib
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Header
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from config.database import get_db, ensure_schema
from models.user import User, AuthSession
from models.assignment import Assignment
from models.document import Document
from api.deps import current_user
from security import (hash_password, verify_password, new_token, token_hash, DUMMY_PASSWORD_HASH, login_locked, record_login_failure, clear_login_failures)
from services.file_validation import validate_upload
from services.document_extractor import extract_document
from services.text_cleaner import clean_text
from services.analysis_service import analyze_brief, analyze_rubric
from services.rag_service import ask as ask_docs
from services.review_service import review_text
from services.planner import build_plan
from services.serializers import assignment_payload
from services.ai_service import status as ai_status
from ai.services.transcribe import transcribe
from ai.services.model_client import ModelConfigurationError, ModelUnavailableError, ModelRateLimitError, ModelResponseError

app = FastAPI(title="Briefly API", version="1.0.0")

@app.on_event("startup")
def startup():
    ensure_schema()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/health/ready")
def ready():
    return {"status": "ready" if ensure_schema() else "database_unconfigured"}

@app.get("/api/v1/status")
def status():
    return {"status": "ok", "ai": ai_status()}

@app.post("/api/v1/status/ai-check")
def ai_check():
    return ai_status()

class RegisterBody(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)
    name: str = ""
    course: str = ""

class LoginBody(BaseModel):
    email: str
    password: str

class AssignmentBody(BaseModel):
    name: str = Field(min_length=1, max_length=200)

class TextBody(BaseModel):
    text: str = Field(min_length=1, max_length=200000)
    role: str = "brief"

class PlanBody(BaseModel):
    due_date: str
    hours_per_week: int = Field(ge=1, le=80)
    size: str = "Medium"

class AskBody(BaseModel):
    question: str = Field(min_length=1, max_length=1000)

class SettingsBody(BaseModel):
    lock: bool | None = None
    ask_pw: bool | None = None
    remind: bool | None = None
    plan: bool | None = None
    review: bool | None = None

def _user_json(user):
    return {"user_id": user.user_id, "email": user.email, "name": user.name,
            "course": user.course, "settings": user.settings or {}}

def _owned(db, assignment_id, user):
    item = db.query(Assignment).filter_by(assignment_id=assignment_id, user_id=user.user_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Assignment not found.")
    return item

def _documents(db, assignment_id):
    return db.query(Document).filter_by(assignment_id=assignment_id).all()

@app.post("/api/v1/auth/register")
def register(body: RegisterBody, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    if "@" not in email or len(email) > 320:
        raise HTTPException(status_code=422, detail="Enter a valid email address.")
    if db.query(User).filter_by(email=email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = User(user_id=uuid.uuid4().hex, email=email, name=body.name.strip(),
        course=body.course.strip(), password_hash=hash_password(body.password),
        settings={"lock": True, "remind": True, "plan": True, "review": True, "ask_pw": False})
    db.add(user)
    db.commit()
    return {"created": True, "user": _user_json(user)}

@app.post("/api/v1/auth/login")
def login(body: LoginBody, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    if login_locked(email):
        raise HTTPException(status_code=429, detail="Too many incorrect attempts. Try again in 15 minutes.")
    user = db.query(User).filter_by(email=email).first()
    password_ok = verify_password(body.password, user.password_hash if user else DUMMY_PASSWORD_HASH)
    if not user or not password_ok:
        record_login_failure(email)
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")
    clear_login_failures(email)
    token = new_token()
    session = AuthSession(session_id=uuid.uuid4().hex, user_id=user.user_id,
        token_hash=token_hash(token), expires_at=datetime.now(timezone.utc) + timedelta(days=7))
    db.add(session)
    db.commit()
    return {"token": token, "user": _user_json(user)}

@app.post("/api/v1/auth/logout")
def logout(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if authorization and authorization.startswith("Bearer "):
        digest = token_hash(authorization[7:])
        db.query(AuthSession).filter(AuthSession.token_hash == digest).delete()
        db.commit()
    return {"ok": True}

@app.get("/api/v1/auth/me")
def me(user: User = Depends(current_user)):
    return _user_json(user)

@app.put("/api/v1/auth/settings")
def update_settings(body: SettingsBody, db: Session = Depends(get_db), user: User = Depends(current_user)):
    values = body.model_dump(exclude_unset=True)
    settings = dict(user.settings or {})
    settings.update(values)
    user.settings = settings
    db.commit()
    return {"settings": settings}

@app.get("/api/v1/auth/storage")
def storage(user: User = Depends(current_user)):
    return {"limit_mb": 200, "used_mb": 0}

@app.delete("/api/v1/auth/me")
def delete_account(db: Session = Depends(get_db), user: User = Depends(current_user)):
    assignment_ids = [row.assignment_id for row in db.query(Assignment).filter_by(user_id=user.user_id).all()]
    if assignment_ids:
        db.query(Document).filter(Document.assignment_id.in_(assignment_ids)).delete(synchronize_session=False)
        db.query(Assignment).filter(Assignment.assignment_id.in_(assignment_ids)).delete(synchronize_session=False)
    db.query(AuthSession).filter_by(user_id=user.user_id).delete(synchronize_session=False)
    db.delete(user)
    db.commit()
    return {"deleted": True}

@app.get("/api/v1/assignments")
def list_assignments(db: Session = Depends(get_db), user: User = Depends(current_user)):
    items = db.query(Assignment).filter_by(user_id=user.user_id).order_by(Assignment.created_at.desc()).all()
    return [assignment_payload(item, _documents(db, item.assignment_id)) for item in items]

@app.post("/api/v1/assignments")
def create_assignment(body: AssignmentBody, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if db.query(Assignment).filter_by(user_id=user.user_id).count() >= 30:
        raise HTTPException(status_code=409, detail="You can create up to 30 assignments.")
    item = Assignment(assignment_id=uuid.uuid4().hex, user_id=user.user_id, name=body.name.strip())
    db.add(item)
    db.commit()
    db.refresh(item)
    return assignment_payload(item, [])

@app.get("/api/v1/assignments/{assignment_id}")
def get_assignment(assignment_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = _owned(db, assignment_id, user)
    return assignment_payload(item, _documents(db, assignment_id))

@app.patch("/api/v1/assignments/{assignment_id}")
def rename_assignment(assignment_id: str, body: AssignmentBody, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = _owned(db, assignment_id, user)
    item.name = body.name.strip()
    db.commit()
    return assignment_payload(item, _documents(db, assignment_id))

@app.delete("/api/v1/assignments/{assignment_id}")
def delete_assignment(assignment_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = _owned(db, assignment_id, user)
    db.delete(item)
    db.commit()
    return {"deleted": True}

@app.post("/api/v1/assignments/{assignment_id}/documents")
async def upload_document(assignment_id: str, role: str = Form("brief"), file: UploadFile = File(...),
                          db: Session = Depends(get_db), user: User = Depends(current_user)):
    _owned(db, assignment_id, user)
    content = await file.read()
    suffix = validate_upload(file.filename or "document.txt", content)
    try:
        pages = extract_document(file.filename or "document", content)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    pages = [{"file": p["file"], "page": p["page"], "text": clean_text(p["text"])} for p in pages]
    extracted = "\n\n".join(page["text"] for page in pages)
    category = role if role in {"brief", "rubric", "notes", "draft"} else "brief"
    doc = Document(document_id=uuid.uuid4().hex, user_id=user.user_id, assignment_id=assignment_id,
        file_name=file.filename or "upload", document_type=suffix[1:], document_category=category,
        extracted_text=extracted, content_hash=hashlib.sha256(content).hexdigest(),
        page_count=len(pages), pages=pages)
    db.add(doc)
    db.commit()
    return {"id": doc.document_id, "file_name": doc.file_name, "document_category": category,
            "processing_status": "processed", "page_count": len(pages)}

@app.post("/api/v1/assignments/{assignment_id}/documents/text")
def add_text(assignment_id: str, body: TextBody, db: Session = Depends(get_db), user: User = Depends(current_user)):
    _owned(db, assignment_id, user)
    category = body.role if body.role in {"brief", "rubric", "notes", "draft"} else "brief"
    text = clean_text(body.text)
    pages = [{"file": "Pasted text", "page": 1, "text": text}]
    doc = Document(document_id=uuid.uuid4().hex, user_id=user.user_id, assignment_id=assignment_id,
        file_name="Pasted text", document_type="txt", document_category=category, extracted_text=text,
        content_hash=hashlib.sha256(text.encode()).hexdigest(), page_count=1, pages=pages)
    db.add(doc)
    db.commit()
    return {"id": doc.document_id, "file_name": doc.file_name, "document_category": category, "page_count": 1}

@app.post("/api/v1/assignments/{assignment_id}/brief/analyze")
def brief_analyze(assignment_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    _owned(db, assignment_id, user)
    docs = [doc for doc in _documents(db, assignment_id) if doc.document_category == "brief"]
    if not docs:
        raise HTTPException(status_code=404, detail="Upload a brief before analysing it.")
    return analyze_brief([page for doc in docs for page in (doc.pages or [])])

@app.post("/api/v1/assignments/{assignment_id}/rubric/analyze")
def rubric_analyze(assignment_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    _owned(db, assignment_id, user)
    docs = [doc for doc in _documents(db, assignment_id) if doc.document_category == "rubric"]
    if not docs:
        raise HTTPException(status_code=404, detail="Upload a marking guide before analysing it.")
    return analyze_rubric([page for doc in docs for page in (doc.pages or [])])

@app.put("/api/v1/assignments/{assignment_id}/plan")
def save_plan(assignment_id: str, body: PlanBody, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = _owned(db, assignment_id, user)
    try:
        item.plan = build_plan(body.due_date, body.hours_per_week, body.size)
    except ValueError:
        raise HTTPException(status_code=422, detail="Enter a valid due date.")
    db.commit()
    return item.plan

@app.delete("/api/v1/assignments/{assignment_id}/plan")
def clear_plan(assignment_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    item = _owned(db, assignment_id, user)
    item.plan = {}
    db.commit()
    return {"cleared": True}

@app.post("/api/v1/assignments/{assignment_id}/ask")
def ask(assignment_id: str, body: AskBody, db: Session = Depends(get_db), user: User = Depends(current_user)):
    _owned(db, assignment_id, user)
    return ask_docs(db, assignment_id, body.question)

@app.post("/api/v1/assignments/{assignment_id}/review/text")
def review(assignment_id: str, body: TextBody, db: Session = Depends(get_db), user: User = Depends(current_user)):
    _owned(db, assignment_id, user)
    return review_text(body.text)


@app.post("/api/v1/voice/transcribe")
async def voice_transcribe(file: UploadFile = File(...), lang: str = Form("en-GB"),
                           user: User = Depends(current_user)):
    audio = await file.read()
    if len(audio) > 2 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Audio must be 2 MB or smaller.")
    mime = file.content_type or ""
    if not mime.startswith("audio/"):
        raise HTTPException(status_code=415, detail="Upload an audio recording.")
    try:
        return {"text": transcribe(audio, mime, lang)}
    except ModelConfigurationError:
        raise HTTPException(status_code=503, detail="Voice transcription is not available. Add GEMINI_API_KEY to the app's Secrets.")
    except ModelRateLimitError:
        raise HTTPException(status_code=429, detail="Voice transcription is busy. Please try again later.")
    except ModelResponseError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except ModelUnavailableError:
        raise HTTPException(status_code=503, detail="Voice transcription is temporarily unavailable.")
