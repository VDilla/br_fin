"""Extractive, source-grounded Q&A. The service does not generate assignment text."""
import re
from ai.guardrails import guard_request
NOT_FOUND = "This is not in your uploaded documents. Please ask your lecturer."

def terms(text):
    return {word.lower() for word in re.findall(r"[a-zA-Z0-9]{3,}", text or "")}

def answer_question(question: str, pages: list[dict]):
    refusal = guard_request(question)
    if refusal:
        return {"answer": refusal, "citations": [], "advice": "guidance_only"}
    query = terms(question)
    ranked = []
    for page in pages:
        score = len(query & terms(page.get("text", ""))) / max(1, len(query))
        if score:
            ranked.append((score, page))
    ranked.sort(key=lambda item: item[0], reverse=True)
    if not ranked or ranked[0][0] < 0.15:
        return {"answer": NOT_FOUND, "citations": [], "advice": "not_found"}
    selected = [page for _, page in ranked[:4]]
    sentences = []
    for page in selected:
        for sentence in re.split(r"(?<=[.!?])\\s+", page.get("text", "")):
            if len(terms(sentence) & query) >= max(1, min(2, len(query))):
                sentences.append(sentence.strip())
    return {"answer": " ".join(sentences[:3]) or NOT_FOUND,
        "citations": [{"file":p.get("file", "Document"), "page":p.get("page", 1)} for p in selected],
        "advice": "grounded_extract"}
