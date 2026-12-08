"""Parse supported files in memory. Original uploaded bytes are never saved."""
from io import BytesIO
from pathlib import Path

def extract_document(filename: str, content: bytes) -> list[dict]:
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        for encoding in ("utf-8-sig", "cp1252", "utf-16"):
            try:
                return [{"file": filename, "page": 1, "text": content.decode(encoding)}]
            except UnicodeDecodeError:
                pass
        raise ValueError("The text file encoding could not be read.")
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(content))
        pages = [{"file": filename, "page": i + 1, "text": p.extract_text() or ""} for i, p in enumerate(reader.pages)]
        if not any(p["text"].strip() for p in pages):
            raise ValueError("This PDF appears to be scanned or image-only. Scanned PDFs are not supported.")
        return pages
    if suffix == ".docx":
        from docx import Document
        doc = Document(BytesIO(content))
        return [{"file": filename, "page": 1, "text": "\\n".join(p.text for p in doc.paragraphs)}]
    if suffix == ".pptx":
        from pptx import Presentation
        deck = Presentation(BytesIO(content))
        return [{"file": filename, "page": i + 1, "text": "\\n".join(x.text for x in slide.shapes if hasattr(x, "text"))} for i, slide in enumerate(deck.slides)]
    raise ValueError("Unsupported file type.")
