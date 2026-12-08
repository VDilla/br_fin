from ai.nlp.brief_breakdown import breakdown
from ai.nlp.rubric_parser import parse_rubric

def analyze_brief(pages):
    return breakdown(pages)

def analyze_rubric(pages):
    return {"criteria": parse_rubric(pages)}
