from pathlib import Path
from fastapi import HTTPException

MAX_FILE_BYTES = 10 * 1024 * 1024
ALLOWED = {".pdf", ".docx", ".pptx", ".txt"}

def validate_upload(filename: str, content: bytes) -> str:
    suffix = Path(filename or "").suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(status_code=415, detail="Upload a PDF, DOCX, PPTX or TXT file.")
    if len(content) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="Each file must be 10 MB or smaller.")
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if suffix == ".pdf" and not content.startswith(b"%PDF"):
        raise HTTPException(status_code=415, detail="The file does not appear to be a valid PDF.")
    if suffix in {".docx", ".pptx"} and not content.startswith(b"PK"):
        raise HTTPException(status_code=415, detail="The file content does not match its file type.")
    return suffix
