from fastapi.testclient import TestClient
import jwt
from services.hub.main import app as hub_app
from packages.protocol.python.programmes import (
    PROGRAMME_TYPES, DELIVERY_MODES, WORKFLOW_STATES, ROLES, LOGISTICS_CAPACITIES
)

client = TestClient(hub_app)

def test_programme_types_durations_and_delivery():
    assert "PGDM" in PROGRAMME_TYPES
    assert PROGRAMME_TYPES["PGDM"]["duration"] == "2 years"
    assert "DCBM" in PROGRAMME_TYPES
    assert PROGRAMME_TYPES["DCBM"]["duration"] == "36 weeks"
    assert "HDCM" in PROGRAMME_TYPES
    assert PROGRAMME_TYPES["HDCM"]["duration"] == "26/36/52 weeks"
    assert "SECTORAL_DIPLOMA" in PROGRAMME_TYPES
    assert PROGRAMME_TYPES["SECTORAL_DIPLOMA"]["duration"] == "10-12 weeks"
    assert "MDP" in PROGRAMME_TYPES
    assert PROGRAMME_TYPES["MDP"]["duration"] == "3-5 days"
    assert "SHORT_TERM" in PROGRAMME_TYPES
    
    assert "on_campus" in DELIVERY_MODES
    assert "off_campus" in DELIVERY_MODES

def test_roles_and_logistics_capacities():
    expected_roles = ["ncct_admin", "institute_director", "trainer", "advisory_member", "sponsoring_org", "trainee", "employer"]
    for r in expected_roles:
        assert r in ROLES
        
    assert LOGISTICS_CAPACITIES["hostel"] == 120
    assert LOGISTICS_CAPACITIES["pgdm_hostel"] == 75
    assert LOGISTICS_CAPACITIES["auditorium"] == 200
    assert LOGISTICS_CAPACITIES["disclaimer"] == "Sample data, illustrative"


def get_auth_headers(role: str):
    from services.hub.main import SECRET_KEY
    token = jwt.encode({"role": role}, SECRET_KEY, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}

def test_server_side_auth_401_403_workflow():
    # 401: missing X-User-Role header
    res1 = client.post("/api/programmes/workflow", json={"programme_id": "prog_draft_01", "target_state": "advisory_review"})
    assert res1.status_code == 401
    assert "Authentication required: missing or invalid Bearer token" in res1.json()["detail"]

    # 403: unauthorized role for advisory_review (e.g. trainee or employer)
    res2 = client.post("/api/programmes/workflow", json={"programme_id": "prog_draft_01", "target_state": "advisory_review"}, headers=get_auth_headers("trainee"))
    assert res2.status_code == 403
    assert "does not have permission" in res2.json()["detail"]

    res3 = client.post("/api/programmes/workflow", json={"programme_id": "prog_draft_01", "target_state": "advisory_review"}, headers=get_auth_headers("employer"))
    assert res3.status_code == 403

    # 200: trainer role can transition to advisory_review
    res4 = client.post("/api/programmes/workflow", json={"programme_id": "prog_draft_01", "target_state": "advisory_review"}, headers=get_auth_headers("trainer"))
    assert res4.status_code == 200
    assert res4.json()["new_state"] == "advisory_review"

    # 403: trainer cannot approve advisory_review -> approved
    res5 = client.post("/api/programmes/workflow", json={"programme_id": "prog_draft_01", "target_state": "approved"}, headers=get_auth_headers("trainer"))
    assert res5.status_code == 403

    # 200: advisory_member can approve
    res6 = client.post("/api/programmes/workflow", json={"programme_id": "prog_draft_01", "target_state": "approved"}, headers=get_auth_headers("advisory_member"))
    assert res6.status_code == 200
    assert res6.json()["new_state"] == "approved"


def get_auth_headers(role: str):
    from services.hub.main import SECRET_KEY
    token = jwt.encode({"role": role}, SECRET_KEY, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}

def test_server_side_auth_nominations():
    # 401: missing header
    res1 = client.post("/api/nominations", json={
        "sponsoring_org_id": "sp_org_state_coop",
        "candidate_name": "Test Candidate",
        "candidate_phone": "+919999988888",
        "programme_id": "prog_mdp_pacs"
    })
    assert res1.status_code == 401

    # 403: trainee cannot create nomination
    res2 = client.post("/api/nominations", json={
        "sponsoring_org_id": "sp_org_state_coop",
        "candidate_name": "Test Candidate",
        "candidate_phone": "+919999988888",
        "programme_id": "prog_mdp_pacs"
    }, headers=get_auth_headers("trainee"))
    assert res2.status_code == 403

    # 200: sponsoring_org can create nomination
    res3 = client.post("/api/nominations", json={
        "sponsoring_org_id": "sp_org_state_coop",
        "candidate_name": "Test Candidate",
        "candidate_phone": "+919999988888",
        "programme_id": "prog_mdp_pacs"
    }, headers=get_auth_headers("sponsoring_org"))
    assert res3.status_code == 200
    nom_id = res3.json()["nomination"]["id"]

    # Decision: 403 for sponsoring_org
    res4 = client.post(f"/api/nominations/{nom_id}/decision", json={"decision": "accepted"}, headers=get_auth_headers("sponsoring_org"))
    assert res4.status_code == 403

    # Decision: 200 for institute_director
    res5 = client.post(f"/api/nominations/{nom_id}/decision", json={"decision": "accepted"}, headers=get_auth_headers("institute_director"))
    assert res5.status_code == 200
    assert res5.json()["decision"] == "accepted"
