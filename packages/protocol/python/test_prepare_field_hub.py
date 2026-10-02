from fastapi.testclient import TestClient

import jwt
def get_auth_headers(role: str):
    from services.hub.main import SECRET_KEY
    token = jwt.encode({"role": role}, SECRET_KEY, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}

from services.hub.main import app as hub_app
from packages.protocol.python.crypto import generate_key_pair, sign_event, HLC, generate_uuidv7
from packages.protocol.python.events import EventType

client = TestClient(hub_app)

def test_prepare_field_hub_flow_and_full_offline_day():
    # Step 1: Online Preparation
    prep_res = client.post("/api/hub/prepare", json={"programme_id": "prog_mdp_pacs"}, headers=get_auth_headers("trainer"))
    assert prep_res.status_code == 200
    data = prep_res.json()
    assert data["status"] == "ready_for_offline_operation"
    checklist = data["checklist"]
    assert checklist["content_packs"]["downloaded"] is True
    assert checklist["roster"]["downloaded"] is True
    assert checklist["public_keys"]["downloaded"] is True
    assert checklist["session_schedule"]["downloaded"] is True
    assert checklist["free_storage"]["status"] == "ok"

    # Step 2: Cut network (Simulated offline operation for a full day on hub with no external connectivity)
    # Register learner offline
    priv, pub = generate_key_pair()
    learner_id = "learner_offline_day_1"
    
    reg_ev = {
        "id": generate_uuidv7(),
        "device_id": "dev_offline_hub_kiosk",
        "learner_id": learner_id,
        "programme_id": "prog_mdp_pacs",
        "type": EventType.LEARNER_REGISTERED.value,
        "payload": {
            "name": "Offline Trainee 01",
            "phone": "+919876543299",
            "institution_id": "RICM Chandigarh",
            "public_key": pub
        },
        "hlc": HLC.now("dev_offline_hub_kiosk").to_str()
    }
    reg_ev["sig"] = sign_event(reg_ev, priv)
    r1 = client.post("/api/events", json=reg_ev)
    assert r1.status_code == 200, "Registration failed offline"

    # Full Day Operation: Morning Attendance
    att_ev = {
        "id": generate_uuidv7(),
        "device_id": "dev_offline_hub_kiosk",
        "learner_id": learner_id,
        "programme_id": "prog_mdp_pacs",
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {"session_id": "day1_session_morning", "status": "PRESENT"},
        "hlc": HLC.now("dev_offline_hub_kiosk").to_str()
    }
    att_ev["sig"] = sign_event(att_ev, priv)
    r2 = client.post("/api/events", json=att_ev)
    assert r2.status_code == 200, "Attendance failed offline"

    # Full Day Operation: Lesson 1 & 2 Completed
    l1_ev = {
        "id": generate_uuidv7(),
        "device_id": "dev_offline_hub_kiosk",
        "learner_id": learner_id,
        "programme_id": "prog_mdp_pacs",
        "type": EventType.LESSON_COMPLETED.value,
        "payload": {"course_id": "course_dfl", "lesson_id": "lesson_1"},
        "hlc": HLC.now("dev_offline_hub_kiosk").to_str()
    }
    l1_ev["sig"] = sign_event(l1_ev, priv)
    r3 = client.post("/api/events", json=l1_ev)
    assert r3.status_code == 200, "Lesson completion failed offline"

    # Full Day Operation: End of Day Quiz Attempt
    q_ev = {
        "id": generate_uuidv7(),
        "device_id": "dev_offline_hub_kiosk",
        "learner_id": learner_id,
        "programme_id": "prog_mdp_pacs",
        "type": EventType.QUIZ_ATTEMPT.value,
        "payload": {"quiz_id": "quiz_dfl_01", "score": 5, "total": 5, "percentage": 100.0, "passed": True},
        "hlc": HLC.now("dev_offline_hub_kiosk").to_str()
    }
    q_ev["sig"] = sign_event(q_ev, priv)
    r4 = client.post("/api/events", json=q_ev)
    assert r4.status_code == 200, "Quiz attempt failed offline"

    # Query local projections to verify 100% offline completion
    proj_res = client.get("/api/projections")
    assert proj_res.status_code == 200
    proj = proj_res.json()
    assert learner_id in proj["learners"]
    assert f"{learner_id}:day1_session_morning" in proj["attendance"]
    assert f"{learner_id}:quiz_dfl_01" in proj["quiz_results"]
    assert proj["quiz_results"][f"{learner_id}:quiz_dfl_01"]["passed"] is True
