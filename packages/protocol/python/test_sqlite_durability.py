import os
import sqlite3
import pytest
from services.hub.db import init_db, save_event, get_all_events
from packages.protocol.python.crypto import generate_uuidv7, HLC

TEST_DB_PATH = "scratch/test_durability.db"

def test_sqlite_wal_durability_and_crash_recovery(tmp_path):
    db_file = os.path.join(tmp_path, "durability_hub.db")
    init_db(db_file)

    # Verify WAL mode and synchronous FULL pragmas
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    cursor.execute("PRAGMA journal_mode;")
    mode = cursor.fetchone()[0]
    cursor.execute("PRAGMA synchronous;")
    sync_val = cursor.fetchone()[0]
    conn.close()

    assert mode.upper() == "WAL"
    # synchronous FULL is represented by 2 or 3 in SQLite
    assert sync_val in (2, 3)

    # Ingest 50 acknowledged events
    ack_events = []
    for i in range(50):
        ev = {
            "id": generate_uuidv7(),
            "device_id": "dev_test_durability",
            "learner_id": f"learner_{i}",
            "programme_id": "prog_ncct_01",
            "type": "ATTENDANCE_MARKED",
            "payload": {"session_id": "s1", "index": i},
            "hlc": HLC.now("dev_test_durability").to_str(),
            "sig": f"sig_{i}"
        }
        ack_events.append(ev)
        saved = save_event(ev, db_path=db_file)
        assert saved is True

    # Simulate abrupt process kill mid-write (uncommitted transaction)
    conn_crash = sqlite3.connect(db_file)
    cursor_crash = conn_crash.cursor()
    cursor_crash.execute("BEGIN TRANSACTION;")
    cursor_crash.execute("""
        INSERT INTO events (id, device_id, learner_id, programme_id, type, payload, hlc, sig)
        VALUES ('uncommitted_id_999', 'dev_test', 'l999', 'p1', 'ATTENDANCE_MARKED', '{}', 'hlc', 'sig')
    """)
    # Abruptly close socket/connection without commit (process killed)
    conn_crash.close()

    # Restart DB process & recover WAL state
    init_db(db_file)
    recovered_events = get_all_events(db_path=db_file)

    # Verify event log is intact and all 50 acknowledged events exist
    assert len(recovered_events) == 50
    recovered_ids = {e["id"] for e in recovered_events}
    for ev in ack_events:
        assert ev["id"] in recovered_ids
    assert "uncommitted_id_999" not in recovered_ids
