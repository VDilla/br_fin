"""In-process FastAPI transport used in Streamlit Cloud."""
from pathlib import Path
import sys
import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[3]

def _paths():
    for path in (REPO_ROOT, REPO_ROOT / "backend"):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))

@st.cache_resource(show_spinner=False)
def embedded_client():
    _paths()
    from config import database
    from main import app
    from fastapi.testclient import TestClient
    database.ensure_schema()
    # Deliberately not used as a context manager: no separate ASGI server is started.
    return TestClient(app, base_url="http://embedded")

def database_problem():
    _paths()
    from config import database
    if database.get_engine() is None:
        return "DATABASE_URL is not set. Add your Neon connection string to the app's Secrets."
    return None
