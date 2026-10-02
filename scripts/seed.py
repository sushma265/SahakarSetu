import sys
import os
import json
import requests

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from packages.protocol.python.crypto import generate_key_pair, generate_uuidv7, HLC, sign_event
from packages.protocol.python.events import EventType
from packages.protocol.python.merge import EventLog

HUB_URL = os.environ.get("HUB_URL", "http://localhost:8000")
CLOUD_URL = os.environ.get("CLOUD_URL", "http://localhost:8001")

def seed_database():
    print("[+] Seeding SahakarSetu database with test dataset...")
    
    # 2 Institutions
    inst1 = "RICM Chandigarh"
    inst2 = "RICM Patna"
    prog_id = "prog_ncct_01"
    course_id = "course_dfl"

    # 12 Learners
    learners_data = [
        ("learner_1", "Ramesh Kumar", "+919876543210", inst1),
        ("learner_2", "Priya Sharma", "+919876543211", inst1),
        ("learner_3", "Amit Singh", "+919876543212", inst1),
        ("learner_4", "Sunita Devi", "+919876543213", inst1),
        ("learner_5", "Rajesh Verma", "+919876543214", inst1),
        ("learner_6", "Vikram Patel", "+919876543215", inst1),
        ("learner_7", "Ananya Roy", "+919876543216", inst2),
        ("learner_8", "Suresh Yadav", "+919876543217", inst2),
        ("learner_9", "Kavita Rao", "+919876543218", inst2),
        ("learner_10", "Manoj Das", "+919876543219", inst2),
        ("learner_11", "Deepak Gupta", "+919876543220", inst2),
        ("learner_12", "Pooja Nair", "+919876543221", inst2),
    ]

    events = []
    keys = {}

    for l_id, name, phone, inst in learners_data:
        priv, pub = generate_key_pair()
        keys[l_id] = (priv, pub)
        
        reg_ev = {
            "id": generate_uuidv7(),
            "device_id": f"dev_{l_id}",
            "learner_id": l_id,
            "programme_id": prog_id,
            "type": EventType.LEARNER_REGISTERED.value,
            "payload": {
                "name": name,
                "phone": phone,
                "institution_id": inst,
                "public_key": pub
            },
            "hlc": HLC.now(f"dev_{l_id}").to_str()
        }
        reg_ev["sig"] = sign_event(reg_ev, priv)
        events.append(reg_ev)

        # Add Lesson 1 completed for learner 1-6
        if int(l_id.split("_")[1]) <= 6:
            l1_ev = {
                "id": generate_uuidv7(),
                "device_id": f"dev_{l_id}",
                "learner_id": l_id,
                "programme_id": prog_id,
                "type": EventType.LESSON_COMPLETED.value,
                "payload": {"course_id": course_id, "lesson_id": "lesson_1"},
                "hlc": HLC.now(f"dev_{l_id}").to_str()
            }
            l1_ev["sig"] = sign_event(l1_ev, priv)
            events.append(l1_ev)

    # 1 Deliberately Conflicting Event Pair for Demo (Learner 1 attendance from two devices)
    l1_priv = keys["learner_1"][0]
    att_ev1 = {
        "id": generate_uuidv7(),
        "device_id": "dev_trainer_phone_A",
        "learner_id": "learner_1",
        "programme_id": prog_id,
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {"session_id": "session_morning", "status": "PRESENT"},
        "hlc": "1760000000000:00001:dev_trainer_phone_A"
    }
    att_ev1["sig"] = sign_event(att_ev1, l1_priv)

    att_ev2 = {
        "id": generate_uuidv7(),
        "device_id": "dev_hub_kiosk_B",
        "learner_id": "learner_1",
        "programme_id": prog_id,
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {"session_id": "session_morning", "status": "PRESENT"},
        "hlc": "1760000000050:00001:dev_hub_kiosk_B"
    }
    att_ev2["sig"] = sign_event(att_ev2, l1_priv)

    # 1 Out-of-Window Event (Gets QUARANTINED)
    att_quarantine = {
        "id": generate_uuidv7(),
        "device_id": "dev_trainer_phone_A",
        "learner_id": "learner_1",
        "programme_id": prog_id,
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {"session_id": "session_evening", "status": "OUT_OF_WINDOW", "is_out_of_window": True},
        "hlc": HLC.now("dev_trainer_phone_A").to_str()
    }
    att_quarantine["sig"] = sign_event(att_quarantine, l1_priv)

    events.extend([att_ev1, att_ev2, att_quarantine])

    print(f"Generated {len(events)} events (including registration, progress, 1 conflict pair, and 1 quarantined out-of-window event).")

    # Push to Hub if running
    try:
        r = requests.post(f"{HUB_URL}/sync/push", json={"events": events, "device_id": "seed_script"})
        if r.status_code == 200:
            print(f"[+] Successfully seeded Hub: {r.json()}")
    except Exception as e:
        print(f"[-] Hub not running locally ({e}), seed data ready for offline demo.")

    # Push to Cloud if running
    try:
        r2 = requests.post(f"{CLOUD_URL}/sync/push", json={"events": events, "device_id": "seed_script"})
        if r2.status_code == 200:
            print(f"[+] Successfully seeded Cloud: {r2.json()}")
    except Exception as e:
        print(f"[-] Cloud not running locally ({e}), seed data ready for offline demo.")

if __name__ == "__main__":
    seed_database()
