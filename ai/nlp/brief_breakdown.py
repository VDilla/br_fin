from __future__ import annotations
import re, json
from pathlib import Path

WORDS = json.loads((Path(__file__).resolve().parents[1] / "instruction_words.json").read_text(encoding="utf-8"))

def _field(value, status="stated", sentence=None, page=None, filename=None):
    evidence = {"sentence": sentence, "page": page, "file": filename} if sentence else None
    return {"value": value, "status": status, "evidence": evidence}

def breakdown(pages: list[dict]) -> dict:
    rows = []
    for source in pages:
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", source.get("text", "")):
            if sentence.strip():
                rows.append((sentence.strip(), source.get("file", "Document"), source.get("page", 1)))
    full = " ".join(row[0] for row in rows)
    word = re.search(r"(?:word limit|maximum of|up to)\s*[:\-]?\s*(\d[\d,]*)\s*words?", full, re.I)
    def find(pattern):
        return next((row for row in rows if re.search(pattern, row[0], re.I)), None)
    def result(row):
        return _field(row[0], "stated", row[0], row[2], row[1]) if row else _field("Not stated", "missing")
    instructions = []
    for sentence, filename, page in rows:
        for term, meaning in WORDS.items():
            if re.search(rf"\b{term}\b", sentence, re.I):
                instructions.append({"word":term,"meaning":meaning,"evidence":sentence,"file":filename,"page":page})
    word_page = next((p.get("page", 1) for p in pages if word and word.group(0) in p.get("text", "")), 1)
    word_result = _field(f"{int(word.group(1).replace(',', '')):,} words", "stated", word.group(0), word_page) if word else _field("Not stated", "missing")
    return {"tasks":result(find(r"\b(you must|you are required to|your task|assignment task)\b")),
        "deliverables":result(find(r"\b(submit|submission|deliverable|upload)\b")),
        "deadline":result(find(r"\b(due|deadline|submit by|submission date)\b")),
        "word_limit":word_result,"instruction_words":instructions,
        "note":"Fields are extracted from uploaded text. Missing means the system could not find a statement."}
