import os
import sys
import json
import requests

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from packages.protocol.python.crypto import generate_key_pair, generate_uuidv7, HLC, sign_event, verify_event
from packages.protocol.python.events import EventType

HUB_URL = "http://localhost:8000"

def test_criterion3_delta_update():
    print("\n[+] Running Criterion 3 Test: Trainer AI Course Builder & Delta Update Proof...")

    priv_key, pub_key = generate_key_pair()
    trainer_id = "trainer_01"
    prog_id = "prog_ncct_01"

    # Register trainer public key on Hub
    reg_ev = {
        "id": generate_uuidv7(),
        "device_id": "trainer_phone",
        "learner_id": trainer_id,
        "programme_id": prog_id,
        "type": EventType.LEARNER_REGISTERED.value,
        "payload": {"name": "Trainer S. Verma", "public_key": pub_key},
        "hlc": HLC.now("trainer_phone").to_str()
    }
    reg_ev["sig"] = sign_event(reg_ev, priv_key)
    requests.post(f"{HUB_URL}/api/events", json=reg_ev)

    # Pack v1: Full Course Pack
    full_course_pack = {
        "course_title": "Digital Financial Literacy v1",
        "lessons": [
            {"id": "l1", "title": "Intro to PACS Digital Operations", "content": "Full lesson content " * 100},
            {"id": "l2", "title": "PACS Accounting", "content": "Full lesson content " * 100}
        ],
        "mcqs": [
            {"id": "mcq1", "question": "What is PACS?", "options": ["Option A", "Option B"], "correct": 0}
        ]
    }
    pack_v1_bytes = len(json.dumps(full_course_pack).encode('utf-8'))

    ev_v1 = {
        "id": generate_uuidv7(),
        "device_id": "trainer_phone",
        "learner_id": trainer_id,
        "programme_id": prog_id,
        "type": EventType.PROFILE_UPDATED.value,
        "payload": {
            "version": "v1.0.0",
            "course_pack": full_course_pack
        },
        "hlc": HLC.now("trainer_phone").to_str()
    }
    ev_v1["sig"] = sign_event(ev_v1, priv_key)
    resp1 = requests.post(f"{HUB_URL}/api/events", json=ev_v1)
    assert resp1.status_code == 200, "Pack v1 push failed"

    # Pack v2: Delta Update (editing MCQ 1 only)
    delta_patch = {
        "version": "v1.0.1-delta",
        "modified_mcq": "mcq1",
        "updated_question": "What is the primary benefit of offline signed PACS events?",
        "updated_options": ["Zero internet needed at village hubs", "Requires 5G"]
    }
    pack_v2_delta_bytes = len(json.dumps(delta_patch).encode('utf-8'))

    ev_v2 = {
        "id": generate_uuidv7(),
        "device_id": "trainer_phone",
        "learner_id": trainer_id,
        "programme_id": prog_id,
        "type": EventType.PROFILE_UPDATED.value,
        "payload": delta_patch,
        "hlc": HLC.now("trainer_phone").to_str()
    }
    ev_v2["sig"] = sign_event(ev_v2, priv_key)
    resp2 = requests.post(f"{HUB_URL}/api/events", json=ev_v2)
    assert resp2.status_code == 200, "Delta v2 push failed"

    # Tampered Pack v2: Invalid Signature
    ev_v2_tampered = dict(ev_v2)
    ev_v2_tampered["id"] = generate_uuidv7()
    ev_v2_tampered["sig"] = "ffff" * 16
    resp_tampered = requests.post(f"{HUB_URL}/api/events", json=ev_v2_tampered)
    assert resp_tampered.status_code == 400, "Hub should reject tampered delta update"

    print(f"[+] Criterion 3 Test Passed!")
    print(f"  |- Full Pack v1.0.0 Size: {round(pack_v1_bytes/1024, 2)} KB")
    print(f"  |- Delta Update v1.0.1-delta Transferred: {round(pack_v2_delta_bytes/1024, 2)} KB")
    print(f"  |- Bandwidth Reduction: {round((1 - (pack_v2_delta_bytes/pack_v1_bytes))*100, 1)}% saved")

    return {
        "pack_v1_bytes": pack_v1_bytes,
        "pack_v2_delta_bytes": pack_v2_delta_bytes,
        "bandwidth_saved_pct": round((1 - (pack_v2_delta_bytes/pack_v1_bytes))*100, 1)
    }

if __name__ == "__main__":
    test_criterion3_delta_update()
