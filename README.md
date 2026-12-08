# Briefly — AI Assignment Companion

Briefly is a student-facing Streamlit app backed by an embedded FastAPI service and a database. It helps students understand assignment briefs, interpret marking criteria, plan their work, ask questions using their own uploaded documents, and self-check a draft.

**GUIDE, NOT GENERATE:** Briefly must never write, rewrite, complete, or solve the student's assignment.

## Architecture

The deployment target is **one Streamlit Community Cloud app + one Neon PostgreSQL database**. The FastAPI application is called in-process from Streamlit using an HTTP-compatible TestClient transport. There is no separate Render service or required BACKEND_API_URL.

- Streamlit main file: frontend/streamlit_app/app.py
- Python version: 3.12 (also intended to run on 3.11)
- Root requirements.txt is the only dependency file.
- Rule-based document analysis and retrieval are the offline-first baseline.
- Gemini is optional; do not fabricate AI results when it is missing or unavailable.
- Uploaded bytes are processed in memory. The data model stores extracted text, page text and document metadata.

## Local setup

Use Python 3.12 and run:

    python -m pip install -r requirements.txt

Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml. For local development you can use:

    DATABASE_URL = "sqlite:///./briefly-local.db"

Start the app from the repository root:

    streamlit run frontend/streamlit_app/app.py

## Exactly three Streamlit Secrets

    GEMINI_API_KEY = "YOUR_REAL_GEMINI_API_KEY"
    GEMINI_MODEL = "gemini-3.5-flash-lite"
    DATABASE_URL = "YOUR_REAL_NEON_CONNECTION_STRING"

Do not commit real API keys or database URLs. The frontend must never display either value.

## Streamlit Community Cloud + Neon

1. Create a Neon project and copy the PostgreSQL connection string.
2. Push this repository to GitHub.
3. In Streamlit Community Cloud, create an app from this repository on branch main.
4. Set Main file path to frontend/streamlit_app/app.py.
5. Choose Python 3.12 in Advanced settings.
6. Add the three values above to Streamlit Secrets and deploy.

See docs/deployment/streamlit-community-cloud-neon.md.

## Tests and verification

Run:

    python -m pytest -q

GitHub Actions tests Python 3.11 and 3.12. The browser workflow is manually triggered. Live Neon connection, a real Gemini key, speech-recognition permissions and Streamlit Cloud deployment still need to be tested in their respective environments.
