from pathlib import Path

SAMPLE_ROOT = Path(__file__).parent / "data" / "synthetic"

def register(client, email="student@example.edu", password="securepass123"):
    return client.post("/api/v1/auth/register", json={
        "email": email, "password": password, "name": "Student", "course": "Computing"
    })
