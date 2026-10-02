from fastapi.testclient import TestClient
from services.cloud.main import app
import uuid

client = TestClient(app)

def test_password_policy_enforcement():
    # Attempt to signup with a password shorter than 8 characters
    response = client.post("/api/auth/signup", json={
        "username": f"testuser_{uuid.uuid4().hex[:8]}",
        "password": "short",
        "role": "trainee"
    })
    
    # Assert that it fails with 400 Bad Request
    assert response.status_code == 400
    assert "Password must be at least 8 characters long" in response.json()["detail"]

    # Attempt with a valid password
    response = client.post("/api/auth/signup", json={
        "username": f"testuser_{uuid.uuid4().hex[:8]}",
        "password": "valid_password_123",
        "role": "trainee"
    })
    
    # Assert that it succeeds
    assert response.status_code == 200
    assert response.json()["status"] == "success"
