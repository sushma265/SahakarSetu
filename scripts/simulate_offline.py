import sys
import os
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from packages.protocol.python.crypto import generate_key_pair, generate_uuidv7, HLC, sign_event
from packages.protocol.python.events import EventType
from packages.protocol.python.merge import EventLog

def run_simulation():
    print("=" * 75)
    print("== SAHAKARSETU DEMO: 3-DAY SAMPLE MDP 'PACS OPERATIONS (ILLUSTRATIVE)' ==")
    print("== Venue: Off-campus PACS Venue on Portable Hub (RICM Chandigarh Node) ==")
    print("=" * 75)

    priv1, pub1 = generate_key_pair()
    pub_keys = {"learner_1": pub1}
    hub_log = EventLog(pub_keys)

    # Day 1-2: Offline Learning, Attendance & Quiz
    print("\n[Day 1 & Day 2: Offline Field Learning on Portable Hub]")
    
    # Registration
    reg_ev = {
        "id": generate_uuidv7(),
        "device_id": "portable_hub_pacs_01",
        "learner_id": "learner_1",
        "programme_id": "prog_mdp_pacs",
        "type": EventType.LEARNER_REGISTERED.value,
        "payload": {
            "name": "Ramesh Kumar",
            "phone": "+919876543210",
            "institution_id": "RICM Chandigarh",
            "public_key": pub1
        },
        "hlc": HLC.now("portable_hub_pacs_01").to_str()
    }
    reg_ev["sig"] = sign_event(reg_ev, priv1)
    hub_log.ingest_event(reg_ev)
    print(f"  [+] Learner Registered: Ramesh Kumar ({learner_id_short(reg_ev['learner_id'])})")

    # Day 1 Session Attendance (Valid)
    att_day1 = {
        "id": generate_uuidv7(),
        "device_id": "portable_hub_pacs_01",
        "learner_id": "learner_1",
        "programme_id": "prog_mdp_pacs",
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {"session_id": "mdp_day1_morning", "status": "PRESENT"},
        "hlc": HLC.now("portable_hub_pacs_01").to_str()
    }
    att_day1["sig"] = sign_event(att_day1, priv1)
    hub_log.ingest_event(att_day1)
    print(f"  [+] Day 1 Morning Attendance Marked")

    # Day 1 Lesson Completed
    lesson_ev = {
        "id": generate_uuidv7(),
        "device_id": "phone_ramesh_01",
        "learner_id": "learner_1",
        "programme_id": "prog_mdp_pacs",
        "type": EventType.LESSON_COMPLETED.value,
        "payload": {"course_id": "course_pacs_ops", "lesson_id": "lesson_pacs_cashbook"},
        "hlc": HLC.now("phone_ramesh_01").to_str()
    }
    lesson_ev["sig"] = sign_event(lesson_ev, priv1)
    hub_log.ingest_event(lesson_ev)
    print(f"  [+] Day 1 Lesson Completed: PACS Cashbook Accounting (Sample data)")

    # Day 2 Assessment Quiz
    quiz_ev = {
        "id": generate_uuidv7(),
        "device_id": "phone_ramesh_01",
        "learner_id": "learner_1",
        "programme_id": "prog_mdp_pacs",
        "type": EventType.QUIZ_ATTEMPT.value,
        "payload": {"quiz_id": "quiz_pacs_01", "score": 5, "total": 5, "percentage": 100.0, "passed": True},
        "hlc": HLC.now("phone_ramesh_01").to_str()
    }
    quiz_ev["sig"] = sign_event(quiz_ev, priv1)
    hub_log.ingest_event(quiz_ev)
    print(f"  [+] Day 2 Assessment Quiz Submitted: 100% (Passed)")

    # Deliberate Out-of-Window Attendance Event -> Gets Quarantined
    print("\n[Out-of-Window Event Simulation]")
    out_of_window_ev = {
        "id": generate_uuidv7(),
        "device_id": "phone_ramesh_01",
        "learner_id": "learner_1",
        "programme_id": "prog_mdp_pacs",
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {"session_id": "mdp_day2_late_night", "status": "OUT_OF_WINDOW", "is_out_of_window": True},
        "hlc": HLC.now("phone_ramesh_01").to_str()
    }
    out_of_window_ev["sig"] = sign_event(out_of_window_ev, priv1)
    ok, msg = hub_log.ingest_event(out_of_window_ev)
    print(f"  [!] Out-of-window attendance attempt: {msg}")
    assert "QUARANTINED" in msg, "Out of window event should be QUARANTINED!"

    # Reconnect & Sync to Institute Node & NCCT Cloud
    print("\n[RECONNECT & SYNC TO INSTITUTE NODE (RICM CHANDIGARH) & NCCT CLOUD]")
    cloud_log = EventLog(pub_keys)
    cloud_log.merge_events(list(hub_log.events_by_id.values()))

    # Projections Check
    proj = cloud_log.compute_projections()
    print(f"\n[PROJECTION & SYNC HEALTH SUMMARY]")
    print(f"  |- Active Total Ingested Events: {proj['total_events']}")
    print(f"  |- Quarantined Queue Count: {proj['quarantined_count']} (Quarantined events DO NOT affect projections)")
    print(f"  |- Quiz Pass Status: {proj['quiz_results']['learner_1:quiz_pacs_01']['passed']}")
    
    print("\n[SUCCESS] DEMO SIMULATION PASSED: Out-of-window event quarantined; projections clean!")
    print("=" * 75)

def learner_id_short(id_str):
    return id_str[:8]

if __name__ == "__main__":
    run_simulation()
