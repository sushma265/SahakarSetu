import random
import pytest
from fastapi.testclient import TestClient
from sahakar_protocol import HLC, make_event, merge, project, fmt_hlc, gen_keypair, learner_id_from_pubkey, sign_event
from services.hub.main import app as hub_app
from services.hub.db import init_db as init_hub_db

def test_zero_loss_under_forced_disconnects():
    """Randomized disconnect/resume test: 4 nodes, 300 steps, 40% links dropping mid-transfer."""
    for seed in range(60):
        rnd = random.Random(seed)
        reps = [[] for _ in range(4)]
        created = set()
        clocks = [HLC(f"d{i}") for i in range(4)]
        for step in range(300):
            r = rnd.randrange(4)
            if rnd.random() < 0.5:
                e = make_event(
                    f"d{r}", "l", "p", "LESSON_COMPLETED",
                    {"course_id": "c", "lesson_id": "l1", "pct": rnd.choice([0, 100])},
                    clocks[r].send(step)
                )
                reps[r] = merge(reps[r], [e])
                created.add(e["id"])
            elif rnd.random() < 0.5: # sync attempt; 40% forced disconnect mid-transfer (partial batch)
                o = rnd.randrange(4)
                batch = reps[o] if rnd.random() > 0.4 else reps[o][: rnd.randrange(len(reps[o]) + 1)]
                reps[r] = merge(reps[r], batch)
        full = merge(*reps)
        assert {e["id"] for e in full} == created # nothing lost
        for r in range(4):
            reps[r] = merge(reps[r], full)
        assert len({str(project(x)) for x in reps}) == 1 # convergence to identical state


from packages.protocol.python.crypto import generate_key_pair, sign_event as sign_event_hex

def test_resumable_cursor_endpoint_sync_hub():
    """Verify endpoint resumable cursor logic under network interruption simulation."""
    init_hub_db()
    with TestClient(hub_app) as client:
        unique_dev = f"dev_resumable_{random.randint(10000, 99999)}"
        priv_hex, pub_hex = generate_key_pair()
        learner_id = f"learner_{unique_dev}"
        
        # Registration event
        reg_ev = {
            "id": f"{unique_dev}-reg-0",
            "device_id": unique_dev,
            "learner_id": learner_id,
            "programme_id": "p1",
            "type": "LEARNER_REGISTERED",
            "payload": {"name": "Test User", "public_key": pub_hex},
            "hlc": f"2000000000000:00000:{unique_dev}"
        }
        reg_ev["sig"] = sign_event_hex(reg_ev, priv_hex)

        events = [reg_ev]
        base_ts = 2000000000100
        for i in range(1, 10):
            ev = {
                "id": f"{unique_dev}-ev-{i}",
                "device_id": unique_dev,
                "learner_id": learner_id,
                "programme_id": "p1",
                "type": "LESSON_COMPLETED",
                "payload": {"course_id": "c1", "lesson_id": f"l{i}", "pct": 100},
                "hlc": f"{base_ts + i:013d}:00000:{unique_dev}"
            }
            ev["sig"] = sign_event_hex(ev, priv_hex)
            events.append(ev)
        
        push_res = client.post("/sync/push", json={"events": events, "device_id": unique_dev}).json()
        assert push_res["added"] == 10

        mid_cursor = events[4]["hlc"]
        
        # Resume pull from mid_cursor
        res2 = client.get(f"/sync/pull?cursor={mid_cursor}").json()
        resumed_ids = [e["id"] for e in res2["events"] if e.get("device_id") == unique_dev]
        expected_ids = [events[i]["id"] for i in range(5, 10)]
        assert resumed_ids == expected_ids
