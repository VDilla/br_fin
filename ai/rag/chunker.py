def chunk_pages(pages, size=150, overlap=30):
    chunks = []
    for page in pages:
        words = (page.get("text") or "").split()
        start = 0
        while start < len(words):
            part = words[start:start + size]
            if part:
                chunks.append({"file":page.get("file","Document"),"page":page.get("page",1),"text":" ".join(part)})
            start += max(1, size - overlap)
    return chunks
