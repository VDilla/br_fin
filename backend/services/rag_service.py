from ai.rag.answer import answer_question
from models.document import Document

def ask(db, assignment_id: str, question: str):
    docs = db.query(Document).filter(Document.assignment_id == assignment_id).all()
    pages = [page for doc in docs for page in (doc.pages or [{"file":doc.file_name,"page":1,"text":doc.extracted_text}])]
    return answer_question(question, pages)
