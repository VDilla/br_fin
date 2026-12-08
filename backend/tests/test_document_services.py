from services.document_extractor import extract_document
from services.text_cleaner import clean_text
from services.file_validation import validate_upload
from fastapi import HTTPException
import pytest

def test_plain_text_extraction_keeps_content():
    pages = extract_document("brief.txt", "Word limit: 1000 words.".encode())
    assert pages[0]["text"].startswith("Word limit")

def test_cleaner_normalizes_extra_whitespace():
    assert clean_text("one   two\n\n\nthree") == "one two\n\nthree"

def test_upload_rejects_unapproved_extension():
    with pytest.raises(HTTPException) as error:
        validate_upload("run.exe", b"content")
    assert error.value.status_code == 415
