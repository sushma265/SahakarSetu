import random
import pytest
from hypothesis import given, settings, strategies as st
from .crypto import generate_key_pair, sign_event, HLC, generate_uuidv7
from .events import EventType
from .merge import EventLog

# Generate deterministic fixed key pairs for Hypothesis testing
PRIV_KEY_1, PUB_KEY_1 = generate_key_pair()
PRIV_KEY_2, PUB_KEY_2 = generate_key_pair()

PUB_KEYS = {
    "learner_1": PUB_KEY_1,
    "learner_2": PUB_KEY_2
}

# Strategy for generating random HLC timestamps (including timestamp/counter ties)
hlc_strategy = st.builds(
    lambda ms, cnt, dev: f"{ms:013d}:{cnt:05d}:{dev}",
    ms=st.integers(min_value=1760000000000, max_value=1760000100000),
    cnt=st.integers(min_value=0, max_value=5),
    dev=st.sampled_from(["dev_phone_A", "dev_hub_B", "dev_kiosk_C"])
)

# Strategy for generating random Event payloads
event_strategy = st.builds(
    lambda e_type, l_id, dev_id, hlc_val, score_val, lesson_num, bad_sig: create_hypothesis_event(
        e_type, l_id, dev_id, hlc_val, score_val, lesson_num, bad_sig
    ),
    e_type=st.sampled_from([
        EventType.LEARNER_REGISTERED.value,
        EventType.LESSON_COMPLETED.value,
        EventType.QUIZ_ATTEMPT.value,
        EventType.ATTENDANCE_MARKED.value,
        EventType.PROFILE_UPDATED.value
    ]),
    l_id=st.sampled_from(["learner_1", "learner_2"]),
    dev_id=st.sampled_from(["dev_phone_A", "dev_hub_B", "dev_kiosk_C"]),
    hlc_val=hlc_strategy,
    score_val=st.integers(min_value=1, max_value=5),
    lesson_num=st.integers(min_value=1, max_value=3),
    bad_sig=st.booleans()
)

def create_hypothesis_event(e_type, l_id, dev_id, hlc_val, score_val, lesson_num, bad_sig):
    priv_key = PRIV_KEY_1 if l_id == "learner_1" else PRIV_KEY_2
    pub_key = PUB_KEYS[l_id]

    payload = {}
    if e_type == EventType.LEARNER_REGISTERED.value:
        payload = {"name": f"Name_{l_id}", "institution_id": "RICM_HUB", "public_key": pub_key}
    elif e_type == EventType.LESSON_COMPLETED.value:
        payload = {"course_id": "course_dfl", "lesson_id": f"lesson_{lesson_num}"}
    elif e_type == EventType.QUIZ_ATTEMPT.value:
        payload = {"quiz_id": "quiz_dfl_01", "score": score_val, "total": 5, "percentage": (score_val / 5) * 100, "passed": score_val >= 3}
    elif e_type == EventType.ATTENDANCE_MARKED.value:
        payload = {"session_id": "session_morning", "status": "PRESENT"}
    elif e_type == EventType.PROFILE_UPDATED.value:
        payload = {"phone": "+919876543210"}

    ev = {
        "id": generate_uuidv7(),
        "device_id": dev_id,
        "learner_id": l_id,
        "programme_id": "prog_ncct_01",
        "type": e_type,
        "payload": payload,
        "hlc": hlc_val
    }

    if bad_sig:
        ev["sig"] = "ffff" * 16 # Invalid signature
    else:
        ev["sig"] = sign_event(ev, priv_key)

    return ev


@settings(max_examples=100, deadline=None)
@given(events_a=st.lists(event_strategy, min_size=1, max_size=15),
       events_b=st.lists(event_strategy, min_size=1, max_size=15))
def test_hypothesis_commutativity(events_a, events_b):
    """Property 1: Commutativity (merge(A, B) == merge(B, A))."""
    log1 = EventLog(PUB_KEYS)
    log1.merge_events(events_a)
    log1.merge_events(events_b)

    log2 = EventLog(PUB_KEYS)
    log2.merge_events(events_b)
    log2.merge_events(events_a)

    assert log1.compute_projections() == log2.compute_projections()


@settings(max_examples=100, deadline=None)
@given(events_a=st.lists(event_strategy, min_size=1, max_size=10),
       events_b=st.lists(event_strategy, min_size=1, max_size=10),
       events_c=st.lists(event_strategy, min_size=1, max_size=10))
def test_hypothesis_associativity(events_a, events_b, events_c):
    """Property 2: Associativity ((A + B) + C == A + (B + C))."""
    # (A + B) + C
    log1 = EventLog(PUB_KEYS)
    log1.merge_events(events_a)
    log1.merge_events(events_b)
    log1.merge_events(events_c)

    # A + (B + C)
    log2 = EventLog(PUB_KEYS)
    log2.merge_events(events_b)
    log2.merge_events(events_c)
    log2.merge_events(events_a)

    assert log1.compute_projections() == log2.compute_projections()


@settings(max_examples=100, deadline=None)
@given(events=st.lists(event_strategy, min_size=1, max_size=20))
def test_hypothesis_idempotence(events):
    """Property 3: Idempotence (merge(A, A) == logA)."""
    log = EventLog(PUB_KEYS)
    log.merge_events(events)
    proj1 = log.compute_projections()

    # Re-merge identical events
    log.merge_events(events)
    proj2 = log.compute_projections()

    assert proj1 == proj2


@settings(max_examples=100, deadline=None)
@given(events=st.lists(event_strategy, min_size=2, max_size=15))
def test_hypothesis_permutation_invariance(events):
    """Property 4: Permutation order invariance over random event orderings."""
    log_base = EventLog(PUB_KEYS)
    log_base.merge_events(events)
    base_proj = log_base.compute_projections()

    shuffled = list(events)
    random.shuffle(shuffled)

    log_shuffled = EventLog(PUB_KEYS)
    log_shuffled.merge_events(shuffled)
    assert log_shuffled.compute_projections() == base_proj


@settings(max_examples=100, deadline=None)
@given(events=st.lists(event_strategy, min_size=1, max_size=25))
def test_hypothesis_event_conservation(events):
    """Property 5: Event Conservation (Merged ID set == Input IDs minus Invalid Signatures)."""
    log = EventLog(PUB_KEYS)
    
    valid_expected_ids = set()
    rejected_ids = set()

    for ev in events:
        ok, msg = log.ingest_event(ev, verify_sig=True)
        if ok:
            valid_expected_ids.add(ev["id"])
        else:
            rejected_ids.add(ev["id"])

    # Verify set equality
    ingested_ids = set(log.events_by_id.keys())
    assert ingested_ids == valid_expected_ids
    assert len(ingested_ids.intersection(rejected_ids)) == 0


@settings(max_examples=50, deadline=None)
@given(events=st.lists(event_strategy, min_size=1, max_size=15))
def test_hypothesis_quarantined_rejected_isolation(events):
    """Property 6: Quarantined or rejected events NEVER alter projections."""
    log = EventLog(PUB_KEYS)
    log.merge_events(events)
    proj_before = log.compute_projections()

    # Add a fake quarantined event
    q_ev = {
        "id": generate_uuidv7(),
        "device_id": "dev_test",
        "learner_id": "learner_1",
        "programme_id": "prog_ncct_01",
        "type": EventType.ATTENDANCE_MARKED.value,
        "payload": {"session_id": "sess_q", "status": "PRESENT", "is_out_of_window": True},
        "hlc": HLC.now("dev_test").to_str(),
        "sig": "sig_dummy"
    }
    log.ingest_event(q_ev, verify_sig=False)
    proj_after_q = log.compute_projections()
    
    # Quarantined event MUST NOT alter projections
    assert proj_before["attendance"] == proj_after_q["attendance"]

    # Reject a quarantined event
    log.reject_event(q_ev["id"])
    proj_after_r = log.compute_projections()
    
    # Rejected event MUST NOT alter projections
    assert proj_before["attendance"] == proj_after_r["attendance"]

