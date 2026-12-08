import re

def review_text(text: str, brief=None, rubric=None):
    words = re.findall(r"\b\w+\b", text or "")
    checks = [
        {"label": "A draft has been provided", "status": "Looks covered" if text.strip() else "May be missing"},
        {"label": "The draft contains substantive content", "status": "Looks covered" if len(words) >= 80 else "Check this"},
    ]
    return {"checks": checks, "word_count": len(words),
            "notice": "This is a self-check, not a grade. Briefly does not rewrite your work."}
