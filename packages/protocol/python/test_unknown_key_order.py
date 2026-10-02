from packages.protocol.python.crypto import generate_key_pair, sign_event, HLC, generate_uuidv7
from packages.protocol.python.events import EventType
from packages.protocol.python.merge import EventLog

def test_unknown_key_order_of_arrival():
    priv, pub = generate_key_pair()
    learner_id = "learner_unknown_test"

    reg_ev = {
        "id": generate_uuidv7(),
        "device_id": "dev_01",
        "learner_id": learner_id,
        "programme_id": "prog_ncct_01",
        "type": EventType.LEARNER_REGISTERED.value,
        "payload": {"name": "Test Learner", "public_key": pub},
        "hlc": "1760000000000:00001:dev_01"
    }
    reg_ev["sig"] = sign_event(reg_ev, priv)

    att_ev = {
        "id": generate_uuidv7(),
        "device_id": "dev_01",
        "learner_id": learner_id,
        "programme_id": "prog_ncct_01",
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {"session_id": "sess_01", "status": "PRESENT"},
        "hlc": "1760000000005:00001:dev_01"
    }
    att_ev["sig"] = sign_event(att_ev, priv)

    # Order 1: Registration event arrives FIRST, then Attendance event
    log1 = EventLog()
    ok1, msg1 = log1.ingest_event(reg_ev, verify_sig=True)
    assert ok1 is True
    ok2, msg2 = log1.ingest_event(att_ev, verify_sig=True)
    assert ok2 is True
    assert "Ingested" in msg2 and "QUARANTINED" not in msg2

    # Order 2: Attendance event arrives FIRST (before registration key is known)
    log2 = EventLog()
    ok3, msg3 = log2.ingest_event(att_ev, verify_sig=True)
    assert ok3 is True
    assert "QUARANTINED" in msg3
    assert "UNKNOWN_KEY" in msg3
    assert att_ev["id"] in log2.quarantined_events
