"""Command-line document parser smoke test."""
import sys
from pathlib import Path
from .document_parser import parse_document

def main(path):
    source = Path(path)
    pages = parse_document(source.name, source.read_bytes())
    for page in pages:
        print(f"{page['file']} · page {page['page']}")
        print(page["text"])

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m ai.document_processing.try_parser FILE")
    main(sys.argv[1])
