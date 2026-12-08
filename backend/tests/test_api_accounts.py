from testing_support import register

def test_register_login_and_profile(backend_client):
    response = register(backend_client)
    assert response.status_code == 200
    login = backend_client.post("/api/v1/auth/login", json={
        "email": "student@example.edu", "password": "securepass123"})
    assert login.status_code == 200
    headers = {"Authorization": "Bearer " + login.json()["token"]}
    profile = backend_client.get("/api/v1/auth/me", headers=headers)
    assert profile.status_code == 200
    assert profile.json()["settings"]["ask_pw"] is False

def test_password_is_required(backend_client):
    register(backend_client)
    response = backend_client.post("/api/v1/auth/login", json={
        "email": "student@example.edu", "password": "wrong-password"})
    assert response.status_code == 401
