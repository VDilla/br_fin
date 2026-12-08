"""Storage policy: extracted text and page metadata only. No source uploads persist."""
STORAGE_LOCATION = "database://extracted-text-only"

def document_storage_record(pages):
    return {
        "text": "\n\n".join(page.get("text", "") for page in pages),
        "pages": pages,
        "storage_location": STORAGE_LOCATION,
    }
