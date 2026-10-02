import random
import pytest
from .crypto import generate_key_pair, sign_event, HLC, generate_uuidv7
from .events import EventType
from .merge import EventLog

def create_sample_events():
    priv1, pub1 = generate_key_pair()
    priv2, pub2 = generate_key_pair()

    pub_keys = {
        "learner_1": pub1,
        "learner_2": pub2
    }

    # Event 1: Learner 1 Registration
    ev1 = {
        "id": generate_uuidv7(),
        "device_id": "dev_phone_1",
        "learner_id": "learner_1",
        "programme_id": "prog_ncct_01",
        "type": EventType.LEARNER_REGISTERED.value,
        "payload": {
            "name": "Ramesh Kumar",
            "phone": "+919876543210",
            "institution_id": "RICM_CHANDIGARH",
            "public_key": pub1
        },
        "hlc": HLC.now("dev_phone_1").to_str()
    }
    ev1["sig"] = sign_event(ev1, priv1)

    # Event 2: Learner 1 Lesson 1 completed
    ev2 = {
        "id": generate_uuidv7(),
        "device_id": "dev_phone_1",
        "learner_id": "learner_1",
        "programme_id": "prog_ncct_01",
        "type": EventType.LESSON_COMPLETED.value,
        "payload": {
            "course_id": "course_dfl",
            "lesson_id": "lesson_1"
        },
        "hlc": HLC.now("dev_phone_1").to_str()
    }
    ev2["sig"] = sign_event(ev2, priv1)

    # Event 3: Learner 1 Quiz Attempt 1 (Failed 40%)
    ev3 = {
        "id": generate_uuidv7(),
        "device_id": "dev_phone_1",
        "learner_id": "learner_1",
        "programme_id": "prog_ncct_01",
        "type": EventType.QUIZ_ATTEMPT.value,
        "payload": {
            "quiz_id": "quiz_dfl_01",
            "score": 2,
            "total": 5,
            "percentage": 40.0,
            "passed": False
        },
        "hlc": HLC.now("dev_phone_1").to_str()
    }
    ev3["sig"] = sign_event(ev3, priv1)

    # Event 4: Learner 1 Quiz Attempt 2 (Passed 80%)
    ev4 = {
        "id": generate_uuidv7(),
        "device_id": "dev_phone_1",
        "learner_id": "learner_1",
        "programme_id": "prog_ncct_01",
        "type": EventType.QUIZ_ATTEMPT.value,
        "payload": {
            "quiz_id": "quiz_dfl_01",
            "score": 4,
            "total": 5,
            "percentage": 80.0,
            "passed": True
        },
        "hlc": HLC.now("dev_phone_1").to_str()
    }
    ev4["sig"] = sign_event(ev4, priv1)

    # Event 5 & 6: Duplicate attendance with conflict
    ev5 = {
        "id": generate_uuidv7(),
        "device_id": "dev_hub_01",
        "learner_id": "learner_1",
        "programme_id": "prog_ncct_01",
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {
            "session_id": "session_morning",
            "status": "PRESENT"
        },
        "hlc": "1760000000000:00001:dev_hub_01"
    }
    ev5["sig"] = sign_event(ev5, priv1)

    ev6 = {
        "id": generate_uuidv7(),
        "device_id": "dev_trainer_phone",
        "learner_id": "learner_1",
        "programme_id": "prog_ncct_01",
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {
            "session_id": "session_morning",
            "status": "PRESENT"
        },
        "hlc": "1760000000100:00001:dev_trainer_phone"
    }
    ev6["sig"] = sign_event(ev6, priv1)

    return pub_keys, [ev1, ev2, ev3, ev4, ev5, ev6]


def test_merge_idempotent():
    pub_keys, events = create_sample_events()
    log1 = EventLog(pub_keys)
    log1.merge_events(events)
    proj1 = log1.compute_projections()

    # Re-merge same events
    log1.merge_events(events)
    proj2 = log1.compute_projections()

    assert proj1 == proj2
    assert proj1["total_events"] == len(events)


def test_merge_commutative():
    pub_keys, events = create_sample_events()
    set_a = events[:3]
    set_b = events[3:]

    # Log 1: A then B
    log1 = EventLog(pub_keys)
    log1.merge_events(set_a)
    log1.merge_events(set_b)

    # Log 2: B then A
    log2 = EventLog(pub_keys)
    log2.merge_events(set_b)
    log2.merge_events(set_a)

    assert log1.compute_projections() == log2.compute_projections()


def test_merge_associative():
    pub_keys, events = create_sample_events()
    a = events[:2]
    b = events[2:4]
    c = events[4:]

    # (A + B) + C
    log1 = EventLog(pub_keys)
    log1.merge_events(a)
    log1.merge_events(b)
    log1.merge_events(c)

    # A + (B + C)
    log2 = EventLog(pub_keys)
    log2.merge_events(b)
    log2.merge_events(c)
    log2.merge_events(a)

    assert log1.compute_projections() == log2.compute_projections()


def test_replaying_permutations():
    pub_keys, events = create_sample_events()
    log_base = EventLog(pub_keys)
    log_base.merge_events(events)
    base_proj = log_base.compute_projections()

    for _ in range(5):
        shuffled = list(events)
        random.shuffle(shuffled)
        test_log = EventLog(pub_keys)
        test_log.merge_events(shuffled)
        assert test_log.compute_projections() == base_proj


def test_signature_rejection():
    pub_keys, events = create_sample_events()
    tampered_event = dict(events[0])
    tampered_event["sig"] = "ffff" * 16 # Bad signature

    log = EventLog(pub_keys)
    ok, msg = log.ingest_event(tampered_event, verify_sig=True)
    assert not ok
    assert "Invalid signature" in msg


def test_attendance_conflict_detection():
    pub_keys, events = create_sample_events()
    log = EventLog(pub_keys)
    log.merge_events(events)
    proj = log.compute_projections()

    att = proj["attendance"].get("learner_1:session_morning") or proj["attendance"].get(("learner_1", "session_morning"))
    assert att is not None
    assert att["total_claims"] == 2
    assert att["has_conflict"] is True
    assert len(att["conflicting_devices"]) == 2
