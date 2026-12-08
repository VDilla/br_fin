"""Compatibility wrapper around the backend in-memory extractor."""
from backend.services.document_extractor import extract_document

def parse_document(filename, content):
    return extract_document(filename, content)
