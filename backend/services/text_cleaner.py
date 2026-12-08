import re

def clean_text(text: str) -> str:
    text = (text or "").replace("\\x00", " ")
    text = re.sub(r"[ \\t]+", " ", text)
    return re.sub(r"\\n{3,}", "\\n\\n", text).strip()
