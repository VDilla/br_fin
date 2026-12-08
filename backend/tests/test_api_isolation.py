from testing_support import register

def test_assignment_is_hidden_from_other_students(backend_client):
    register(backend_client)
    first = backend_client.post("/api/v1/auth/login", json={
        "email":"student@example.edu","password":"securepass123"}).json()
    h1 = {"Authorization":"Bearer " + first["token"]}
    assignment = backend_client.post("/api/v1/assignments",json={"name":"Private work"},headers=h1).json()
    register(backend_client,email="other@example.edu")
    second = backend_client.post("/api/v1/auth/login",json={
        "email":"other@example.edu","password":"securepass123"}).json()
    h2 = {"Authorization":"Bearer " + second["token"]}
    response = backend_client.get("/api/v1/assignments/" + assignment["id"],headers=h2)
    assert response.status_code == 404
