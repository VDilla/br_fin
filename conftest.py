import pytest
from fastapi.testclient import TestClient

@pytest.fixture
def backend_client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    from config import database
    database.reset_engine()
    from main import app
    database.ensure_schema()
    with TestClient(app) as client:
        yield client
    database.reset_engine()
