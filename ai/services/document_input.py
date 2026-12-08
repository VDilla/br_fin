"""Normalize pages for NLP and retrieval."""
from ai.nlp.loader import load_pages
from ai.nlp.cleaner import clean_page

def prepare_document(pages):
    normalized = load_pages(pages)
    return [{**page, "text": clean_page(page["text"])} for page in normalized]
