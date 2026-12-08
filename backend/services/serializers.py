def assignment_payload(item, documents):
    return {"id": item.assignment_id, "name": item.name, "step": 1,
        "rubric_mode": item.rubric_mode,
        "documents": [{"id": d.document_id, "file_name": d.file_name,
            "document_category": d.document_category, "processing_status": d.processing_status,
            "page_count": d.page_count} for d in documents],
        "plan": item.plan or {}, "plan_template": {}, "messages": item.messages or [],
        "checks": item.checks or [], "analyses": {}}
