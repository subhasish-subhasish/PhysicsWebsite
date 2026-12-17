import os
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_physicslab.db")
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def test_health():
    assert client.get("/api/health").json()["status"] == "ok"

def test_public_questions():
    response = client.get("/api/questions")
    assert response.status_code == 200
    assert len(response.json()) >= 1

def test_calculator():
    response = client.post("/api/calculator/evaluate", json={"expression":"sqrt(81)+2^3"})
    assert response.status_code == 200
    assert float(response.json()["result"]) == 17

def test_register_and_student_access():
    import uuid
    email = f"{uuid.uuid4().hex}@example.com"
    r = client.post("/api/auth/register", json={
        "email": email, "full_name": "Test Student",
        "password": "A-Strong-Testing-Password-2026", "education_level": "school"
    })
    assert r.status_code == 201
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    assert client.get("/api/admin/overview", headers=headers).status_code == 403
