import pytest
from fastapi.testclient import TestClient

import jwt
def get_auth_headers(role: str):
    from services.hub.main import SECRET_KEY
    token = jwt.encode({"role": role}, SECRET_KEY, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}

from services.hub.main import app as hub_app
from packages.protocol.python.auth import (
    hash_password_local, verify_password_local, hash_enrolment_code, check_rate_limit
)

client = TestClient(hub_app)

def test_password_hashing_local_only():
    pwd = "SecretPassword123!"
    h1, s1 = hash_password_local(pwd)
    assert h1.startswith("pbkdf2_sha256$")
    assert verify_password_local(pwd, h1) is True
    assert verify_password_local("WrongPassword", h1) is False

def test_single_use_enrolment_codes():
    code = "CODE-1234-2026"
    h_code = hash_enrolment_code(code)
    assert len(h_code) == 64  # SHA-256 hex
    
    # Issue roster via endpoint
    res = client.post("/api/roster/issue", json={"learner_ids": ["learner_test_01"]}, headers=get_auth_headers("trainer"))
    assert res.status_code == 200
    issued_code = res.json()["roster_package"]["enrolment_codes"]["learner_test_01"]
    
    # First login / enrolment succeeds
    res2 = client.post("/api/auth/enrol", json={"enrolment_code": issued_code, "password": "NewLearnerPass123"})
    assert res2.status_code == 200
    assert res2.json()["learner_id"] == "learner_test_01"
    
    # Second attempt with SAME single-use code fails
    res3 = client.post("/api/auth/enrol", json={"enrolment_code": issued_code, "password": "NewLearnerPass123"})
    assert res3.status_code == 400
    assert "Invalid or already used" in res3.json()["detail"]

def test_trainer_key_rebound():
    res = client.post("/api/keys/rebound", json={
        "learner_id": "learner_1",
        "new_public_key": "11223344556677889900aabbccddeeff11223344556677889900aabbccddeeff",
        "trainer_id": "trainer_lead_01"
    }, headers=get_auth_headers("trainer"))
    assert res.status_code == 200
    assert res.json()["status"] == "success"
    assert "event_id" in res.json()
