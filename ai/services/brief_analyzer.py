from ai.nlp.brief_breakdown import breakdown
from .document_input import prepare_document

def analyze_brief(pages):
    return breakdown(prepare_document(pages))
