"""Print extracted text from the synthetic Briefly example documents."""
from pathlib import Path
from .document_parser import parse_document

def main():
    root = Path(__file__).resolve().parents[2] / "data" / "synthetic" / "m3" / "documents"
    for path in sorted(root.glob("*.txt")):
        pages = parse_document(path.name, path.read_bytes())
        print(f"\n## {path.name}")
        for page in pages:
            print(page["text"])

if __name__ == "__main__":
    main()
