# Architecture decisions

- One Streamlit Cloud process hosts the UI and embedded FastAPI service.
- Neon PostgreSQL is the production database; SQLite is for local tests only.
- File bytes are handled in memory; extracted text and page metadata are stored.
- Rule-based analysis and retrieval are the offline-first baseline.
- Gemini is optional and must never invent facts absent from uploaded material.
- Student authorship is a hard guardrail: Briefly guides but does not write submissions.
