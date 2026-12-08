"""Document page loader adapters."""
def load_pages(extracted_pages):
    return [{"file": p.get("file", "Document"), "page": p.get("page", 1),
             "text": p.get("text", "")} for p in extracted_pages]
