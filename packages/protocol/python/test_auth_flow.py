import pytest
import uuid
from fastapi.testclient import TestClient
from services.hub.main import app

client = TestClient(app)

def test_auth_flow_full():
    username = f"newuser_{uuid.uuid4().hex[:8]}"
    password = "password123"

    # Signup
    res = client.post("/api/auth/signup", json={
        "username": username,
        "password": password,
        "role": "trainee"
    })
    assert res.status_code == 200
    assert res.json()["status"] == "success"
    
    # Duplicate signup
    res_dup = client.post("/api/auth/signup", json={
        "username": username,
        "password": password,
        "role": "trainee"
    })
    assert res_dup.status_code == 400

    # Login
    res_log = client.post("/api/auth/login", json={
        "username": username,
        "password": password
    })
    assert res_log.status_code == 200
    token = res_log.json()["token"]
    assert res_log.json()["role"] == "trainee"

    # Wrong password
    res_wrong = client.post("/api/auth/login", json={
        "username": username,
        "password": "wrong"
    })
    assert res_wrong.status_code == 401

    # RBAC failure
    res_rbac = client.post("/api/nominations", json={
        "sponsoring_org_id": "sp_org",
        "candidate_name": "Test",
        "candidate_phone": "123",
        "programme_id": "prog1"
    }, headers={"Authorization": f"Bearer {token}"})
    assert res_rbac.status_code == 403
