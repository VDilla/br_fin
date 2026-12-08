from ai.nlp.rubric_parser import parse_rubric
from .document_input import prepare_document

def analyze_rubric(pages):
    return {"criteria": parse_rubric(prepare_document(pages))}
