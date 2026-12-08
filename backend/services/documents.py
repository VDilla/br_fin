"""Reusable document preparation service functions."""
from services.document_extractor import extract_document
from services.file_validation import validate_upload
from services.text_cleaner import clean_text
from services.storage_service import document_storage_record

def prepare_upload(filename: str, content: bytes):
    validate_upload(filename, content)
    pages = extract_document(filename, content)
    cleaned = [{"file": p.get("file", filename), "page": p.get("page", 1),
                "text": clean_text(p.get("text", ""))} for p in pages]
    return document_storage_record(cleaned)
