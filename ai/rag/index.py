"""In-memory document store. Persistence is deliberately disabled."""
from .chunker import chunk_pages

class DocumentStore:
    def __init__(self, index_dir=None, persist=False):
        self.persist = False
        self.documents = []

    def add_pages(self, pages):
        self.documents.extend(chunk_pages(pages))

    def search(self, query, top_k=4):
        terms = set(query.lower().split())
        scored = []
        for doc in self.documents:
            score = len(terms & set(doc["text"].lower().split()))
            if score:
                scored.append((score, doc))
        return [doc for _, doc in sorted(scored, key=lambda item:item[0], reverse=True)[:top_k]]
