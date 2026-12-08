import re
STOP_WORDS = {"the","and","for","are","with","that","this","from","what","when","where","your","you"}
def tokenize(text):
    return [word.lower() for word in re.findall(r"[a-zA-Z0-9]+", text or "") if word.lower() not in STOP_WORDS]
